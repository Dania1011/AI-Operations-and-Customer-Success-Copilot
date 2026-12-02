
from services.retrieval_service import KnowledgeRetriever


print("\nKNOWLEDGE RETRIEVAL TEST")
print("------------------------")

retriever = KnowledgeRetriever()

print("Knowledge chunks indexed:", len(retriever.chunks))

test_queries = [
    "Customer cannot receive MFA verification code",
    "How do I troubleshoot a failed data export?",
    "Customer reports an incorrect invoice amount",
    "Dashboard is not updating with the latest data"
]

for query in test_queries:
    print("\nQUERY:", query)

    results = retriever.search(query, top_k=3)

    if not results:
        print("No relevant results found.")
        continue

    for result in results:
        print("\nSource:", result["source"])
        print("Section:", result["section"])
        print("Relevance:", result["relevance_score"])
        print("Content:", result["text"][:200])

print("\nVALIDATION")

assert len(retriever.chunks) == 39

mfa_results = retriever.search(
    "Customer cannot receive MFA verification code",
    top_k=3
)

export_results = retriever.search(
    "How do I troubleshoot a failed data export?",
    top_k=3
)

assert mfa_results
assert export_results

assert any(
    result["source"] == "account_access.md"
    for result in mfa_results
)

assert any(
    result["source"] == "data_management.md"
    for result in export_results
)

assert retriever.search("   ") == []

print("PASS: All 39 chunks indexed.")
print("PASS: MFA query retrieved account-access information.")
print("PASS: Data export query retrieved data-management information.")
print("PASS: Empty queries handled correctly.")

print("\nKNOWLEDGE RETRIEVAL COMPLETED")
