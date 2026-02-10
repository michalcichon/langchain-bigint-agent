from dotenv import load_dotenv
from agent.agent import BigIntAgent

load_dotenv()

if __name__ == "__main__":
    agent = BigIntAgent()

    print("BigInt Agent - Ask me anything!")
    print("(Type 'exit' or 'quit' to end the conversation)\n")

    while True:
        query = input("You: ").strip()

        if query.lower() in ['exit', 'quit']:
            print("\nGoodbye!")
            break

        if not query:
            continue

        try:
            result = agent.invoke(query)
            print(f"\nAgent: {result}\n")
        except Exception as e:
            print(f"\nError: {e}\n")
