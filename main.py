from export import QueryExporter
from rag_chain import HealthcareRAGChain


def main():
    """Main interactive CLI"""

    rag = HealthcareRAGChain()
    exporter = QueryExporter()

    print("\n" + "=" * 60)
    print("HEALTHCARE DATA ANALYTICS SYSTEM")
    print("Using: LangChain + RAG + Mistral 7B + Chroma + PostgreSQL")
    print("=" * 60)
    print(f"\nLogging queries to:\n  {exporter.excel_path}\n  {exporter.pdf_path}")

    print("\nExample queries:")
    print("  - Show me high-cost patients")
    print("  - What diagnoses do we have?")
    print("  - List all admissions in cardiology")
    print("  - How many patients are currently admitted?")
    print("  - What's the average billing amount?")

    print("\nCommands:")
    print("  - Type a question to query")
    print("  - Type 'examples' to see sample queries")
    print("  - Type 'exit' to quit")

    print("\n" + "=" * 60 + "\n")

    while True:
        try:
            user_input = input("Your question: ").strip()

            if not user_input:
                continue

            if user_input.lower() == "exit":
                print("\nGoodbye!")
                break

            if user_input.lower() == "examples":
                print("\nExample Queries:")
                examples = [
                    "Show me high-cost patients",
                    "What are the common diagnoses?",
                    "Which departments have the most admissions?",
                    "Tell me about patients over 60 years old",
                    "What's the status of recent admissions?",
                    "Show billing statistics",
                    "List all active treatments",
                ]
                for ex in examples:
                    print(f"  - {ex}")
                print()
                continue

            result = rag.query(user_input)
            rag.display_result(result)
            exporter.log(user_input, result["sources"])

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again.\n")


if __name__ == "__main__":
    main()
