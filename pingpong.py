import asyncio
import sys
import os
import argparse
from dotenv import load_dotenv
from datetime import datetime
from tpsms import TPLinkSMSClient
from tpsms.act import ACT
from tpsms.execute import execute

load_dotenv()

ROUTER_IP = os.getenv("ROUTER_IP", "https://192.168.1.1")
PASSWORD = os.getenv("ROUTER_PASSWORD")
USERNAME = os.getenv("ROUTER_USERNAME", "admin")

PING_TEXT = os.getenv("PING_TEXT", "Ping")
PONG_TEXT = os.getenv("PONG_TEXT", "Pong")

NOTIFY_ENABLED = os.getenv("NOTIFY_ENABLED", "False").lower() in ("true", "1", "yes")
NOTIFY_NUMBER = os.getenv("NOTIFY_NUMBER", "+1234567890")
NOTIFY_SUCCESS = os.getenv("NOTIFY_SUCCESS", "Automated Pong sent.")
NOTIFY_FAILURE = os.getenv("NOTIFY_FAILURE", "Failed to send Pong message.")

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

if not PASSWORD:
    print("Error: ROUTER_PASSWORD environment variable is not set.")
    sys.exit(1)

def parse_arguments():
    parser = argparse.ArgumentParser(description="TP-Link SMS Ping-Pong Bot")
    
    parser.add_argument("--ping", default=PING_TEXT, help=f"Text to search for (default: {PING_TEXT})")
    parser.add_argument("--pong", default=PONG_TEXT, help=f"Text to reply with (default: {PONG_TEXT})")
    
    # Notification options
    parser.add_argument("--notify", action="store_true", help="Enable notifications to default number")
    parser.add_argument("--notify-number", help="Enable notifications and send to this specific number")
    
    args = parser.parse_args()
    
    # Logic: If a number is provided, force notifications to be enabled
    should_notify = args.notify or (args.notify_number is not None) or NOTIFY_ENABLED
    target_number = args.notify_number if args.notify_number else NOTIFY_NUMBER
    
    return args.ping, args.pong, should_notify, target_number

async def get_sent_messages_with_time(client, page=1):
    """
    Fetches sent messages including the sendTime field, which is not returned by the default read_messages.
    """
    # Set Page Number
    actions_page = [
        (
            ACT.SET,
            "LTE_SMS_SENDMSGBOX",
            {"pageNumber": page},
            "0,0,0,0,0,0",
            "0,0,0,0,0,0"
        )
    ]
    await execute(
        client.base_url,
        actions_page,
        encryption=client.context["encryption"],
        sequence=client.context["sequence"],
        session_id=client.context["session_id"],
        token_id=client.context["token_id"],
        auth_times=client.info["authTimes"]
    )

    # Fetch Messages with sendTime
    actions_fetch = [
        (
            ACT.GS,
            "LTE_SMS_SENDMSGENTRY",
            ["index", "to", "content", "sendTime"],
            "0,0,0,0,0,0",
            "0,0,0,0,0,0"
        )
    ]
    result = await execute(
        client.base_url,
        actions_fetch,
        encryption=client.context["encryption"],
        sequence=client.context["sequence"],
        session_id=client.context["session_id"],
        token_id=client.context["token_id"],
        auth_times=client.info["authTimes"]
    )
    
    messages = []
    if result and result.get("error") == 0:
        for action in result.get("actions", []):
            if action["req"][1] == "LTE_SMS_SENDMSGENTRY":
                res = action["res"]
                if isinstance(res, list):
                    for item in res:
                        if "attributes" in item:
                            messages.append(item["attributes"])
                elif isinstance(res, dict) and "attributes" in res:
                    messages.append(res["attributes"])
    return messages

async def main():
    """
    Main function that implements a ping-pong SMS messaging system.
    This async function performs the following operations:
    1. Authenticates with a TP-Link SMS client
    2. Searches for incoming "ping" messages matching specified text
    3. Searches for outgoing "pong" messages matching specified text  
    4. Compares timestamps to determine if a new pong response is needed
    5. Sends pong reply if ping is newer than last pong or no pong exists
    6. Optionally sends notification message after sending pong
    The function will send a pong response if:
    - No previous pong message is found, OR
    - The ping message timestamp is newer than the most recent pong timestamp
    Args:
        Command-line arguments (parsed via argparse):
        - --ping: Custom ping text to search for (optional)
        - --pong: Custom pong text to send (optional)
        - --notify-number: Custom notification number (optional, enables notification)
        - --notify: Enable notification sending to default number (optional)
    Returns:
        None
    Raises:
        Exception: Any authentication, message retrieval, or sending errors
        SystemExit: Exits with code 1 if an error occurs
    """
    # Parse command-line arguments
    ping_text, pong_text, pong_notify, notify_number = parse_arguments()
    
    client = TPLinkSMSClient(
        base_url=ROUTER_IP,
        password=PASSWORD,
        username=USERNAME
    )
    
    try:
        # Authenticate once
        await client.authenticate()
        
        # --- Step 1: Find Ping ---
        print("Checking received messages...")
        # We use the client's read_messages for received as it includes receivedTime
        result = await client.read_messages('received', 1)
        
        received_messages = []
        if result and result.get("error") == 0:
            for action in result.get("actions", []):
                if action["req"][1] == "LTE_SMS_RECVMSGENTRY":
                    res = action["res"]
                    if isinstance(res, list):
                        for item in res:
                            if "attributes" in item:
                                received_messages.append(item["attributes"])
                    elif isinstance(res, dict) and "attributes" in res:
                        received_messages.append(res["attributes"])
        ping = None
        for msg in received_messages:
            content = msg.get("content", "")
            if content.lower().startswith(ping_text.lower()):
                ping = msg
                break
        
        if not ping:
            print("No ping message found. Exiting.")
            return

        print(f"Found ping message from {ping.get('receivedTime')}")
        
        # --- Step 2: Find Pong ---
        print("Checking sent messages...")
        sent_messages = await get_sent_messages_with_time(client, 1)
        
        pong = None
        for msg in sent_messages:
            content = msg.get("content", "")
            if content.strip() == pong_text.strip():
                pong = msg
                break
        
        if pong:
            print(f"Found pong message from {pong.get('sendTime')}")
        else:
            print("No pong message found.")

        # --- Step 3: Compare and Act ---
        should_send = False
        
        if not pong:
            should_send = True
            print("Condition met: No pong found.")
        else:
            ping_time = datetime.strptime(ping.get("receivedTime"), DATE_FORMAT)
            pong_time = datetime.strptime(pong.get("sendTime"), DATE_FORMAT)
            
            if ping_time > pong_time:
                should_send = True
                print("Condition met: Ping is newer than Pong.")
            else:
                print("Condition not met: Pong is newer or equal to Ping.")

        if should_send:
            target_number = ping.get("from")
            print(f"Sending '{pong_text}' to {target_number}...")
            send_result = await client.send_sms(target_number, pong_text)
            print(f"Send result: {send_result}")

            if send_result is None:
                print(f"Failed to send Pong message, reporting error to {notify_number}...")
                await client.send_sms(notify_number, NOTIFY_FAILURE)
            elif pong_notify:
                print(f"Sending success notification to {notify_number}...")
                await client.send_sms(notify_number, NOTIFY_SUCCESS)
        else:
            print("No action required.")

    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
