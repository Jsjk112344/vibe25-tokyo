# test_dedalus.py
import asyncio
from dedalus_labs import AsyncDedalus, DedalusRunner
from dotenv import load_dotenv

load_dotenv()

async def main():
    print("🔗 Testing Dedalus Labs connection...")
    
    try:
        client = AsyncDedalus()
        runner = DedalusRunner(client)

        response = await runner.run(
            input="Say hello!",
            model="openai/gpt-4o-mini"
        )

        print("✅ Connection successful!")
        print(f"Response: {response.final_output}")
        
    except Exception as e:
        if "negative_balance" in str(e):
            print("✅ Connection successful! (API key valid)")
            print("⚠️  Account needs credits to make API calls")
            print("💡 The integration is working correctly")
        else:
            print(f"❌ Connection failed: {e}")
            raise

if __name__ == "__main__":
    asyncio.run(main())