import asyncio
import sys
import os
from dotenv import load_dotenv
from tpsms import TPLinkSMSClient

load_dotenv()

async def main():
    if len(sys.argv) < 3:
        print("Usage: python send.py <phone_number> <message>")
        print("Example: python send.py 1234567890 'Hello World'")
        sys.exit(1)
    
    phone = sys.argv[1]
    message = sys.argv[2]
    
    client = TPLinkSMSClient(
        base_url=os.getenv("ROUTER_IP", "https://192.168.1.1"),
        password=os.getenv("ROUTER_PASSWORD"),
        username=os.getenv("ROUTER_USERNAME", "admin")
    )

    if not os.getenv("ROUTER_PASSWORD"):
        print("Error: ROUTER_PASSWORD environment variable is not set.")
        sys.exit(1)
    
    result = await client.send_sms(phone, message)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())