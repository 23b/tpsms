import asyncio
import os
from dotenv import load_dotenv
from tpsms import TPLinkSMSClient

load_dotenv()

async def main():
    client = TPLinkSMSClient(
        base_url=os.getenv("ROUTER_IP", "https://192.168.1.1"),
        password=os.getenv("ROUTER_PASSWORD"),
        username=os.getenv("ROUTER_USERNAME", "admin")
    )
    
    if not os.getenv("ROUTER_PASSWORD"):
        print("Error: ROUTER_PASSWORD environment variable is not set.")
        return
    
    try:
        result = await client.read_messages('received', 1)
        
        messages = []
        if result and result.get("error") == 0:
            for action in result.get("actions", []):
                if action["req"][1] == "LTE_SMS_RECVMSGENTRY":
                    res = action["res"]
                    if isinstance(res, list):
                        for item in res:
                            if "attributes" in item:
                                messages.append(item["attributes"])
                    elif isinstance(res, dict) and "attributes" in res:
                        messages.append(res["attributes"])
        
        if messages:
            latest = messages[0]
            print(f"Latest Message:")
            print(f"From: {latest.get('from')}")
            print(f"Time: {latest.get('receivedTime')}")
            print(f"Content: {latest.get('content')}")
        else:
            print("No received messages found.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
