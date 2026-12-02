
from services.retrieval_service import KnowledgeRetriever


class KnowledgeAgent:

    def __init__(self):
        self.retriever = KnowledgeRetriever()

    def investigate(self, query: str, top_k: int = 4) -> dict:
        """
        Retrieve relevant knowledge-base information
        and return it with source references.
        """

        if not query or not query.strip():
            return {
                "success": False,
                "message": "A question is required.",
                "query": query,
                "results": [],
                "sources": [],
                "context": ""
            }

        try:
            results = self.retriever.search(query, top_k=top_k)

            if not results:
                return {
                    "success": True,
                    "message": "No relevant knowledge-base information found.",
                    "query": query,
                    "results": [],
                    "sources": [],
                    "context": ""
                }

            sources = sorted({
                result["source"] for result in results
            })

            context_parts = []

            for number, result in enumerate(results, start=1):
                context_parts.append(
                    f"[Evidence {number}]\n"
                    f"Document: {result['document_title']}\n"
                    f"Source: {result['source']}\n"
                    f"Section: {result['section']}\n"
                    f"Relevance score: {result['relevance_score']}\n"
                    f"Content:\n{result['text']}"
                )

            context = "\n\n".join(context_parts)

            return {
                "success": True,
                "message": f"Retrieved {len(results)} relevant knowledge passages.",
                "query": query,
                "results": results,
                "sources": sources,
                "context": context
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Knowledge retrieval failed: {str(error)}",
                "query": query,
                "results": [],
                "sources": [],
                "context": ""
            }


if __name__ == "__main__":
    agent = KnowledgeAgent()

    question = "Customer cannot receive MFA verification code"

    response = agent.investigate(question)

    print("\nKNOWLEDGE AGENT TEST")
    print("-------------------")
    print("Question:", question)
    print("Success:", response["success"])
    print("Message:", response["message"])

    print("\nSOURCES:")
    for source in response["sources"]:
        print("-", source)

    print("\nRETRIEVED EVIDENCE:")
    print(response["context"])
