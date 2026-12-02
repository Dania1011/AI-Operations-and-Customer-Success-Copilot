
import math
import re
from collections import Counter, defaultdict

from services.document_processor import load_knowledge_documents


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been",
    "being", "to", "of", "in", "on", "for", "with", "and", "or",
    "but", "how", "what", "why", "when", "where", "can", "could",
    "would", "should", "do", "does", "did", "my", "our", "their",
    "this", "that", "it", "i", "we", "you", "me", "they", "from"
}


def tokenize(text: str) -> list:
    """Convert text into lowercase tokens and remove common stop words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS]


class KnowledgeRetriever:

    def __init__(self):
        self.chunks = load_knowledge_documents()
        self.document_frequencies = defaultdict(int)
        self.chunk_vectors = []

        self._build_index()

    def _build_index(self):
        """Build a simple TF-IDF index from the knowledge chunks."""

        tokenized_chunks = [
            tokenize(chunk["text"] + " " + chunk["section"])
            for chunk in self.chunks
        ]

        total_chunks = len(tokenized_chunks)

        for tokens in tokenized_chunks:
            for word in set(tokens):
                self.document_frequencies[word] += 1

        for tokens in tokenized_chunks:
            counts = Counter(tokens)
            vector = {}

            for word, count in counts.items():
                tf = 1 + math.log(count)
                df = self.document_frequencies[word]
                idf = math.log((total_chunks + 1) / (df + 1)) + 1
                vector[word] = tf * idf

            self.chunk_vectors.append(vector)

    def _vectorize_query(self, query: str) -> dict:
        """Convert the user's question into a TF-IDF vector."""

        tokens = tokenize(query)
        counts = Counter(tokens)
        total_chunks = len(self.chunks)

        vector = {}

        for word, count in counts.items():
            df = self.document_frequencies.get(word, 0)

            if df == 0:
                continue

            tf = 1 + math.log(count)
            idf = math.log((total_chunks + 1) / (df + 1)) + 1
            vector[word] = tf * idf

        return vector

    @staticmethod
    def _cosine_similarity(vector_a: dict, vector_b: dict) -> float:
        """Calculate cosine similarity between two sparse vectors."""

        if not vector_a or not vector_b:
            return 0.0

        dot_product = sum(
            value * vector_b.get(word, 0.0)
            for word, value in vector_a.items()
        )

        magnitude_a = math.sqrt(
            sum(value ** 2 for value in vector_a.values())
        )

        magnitude_b = math.sqrt(
            sum(value ** 2 for value in vector_b.values())
        )

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return dot_product / (magnitude_a * magnitude_b)

    def search(self, query: str, top_k: int = 3) -> list:
        """Return relevant knowledge chunks with section-level diversity."""

        if not query or not query.strip():
            return []

        query_vector = self._vectorize_query(query)

        if not query_vector:
            return []

        results = []

        # STEP 1: Calculate relevance scores for all chunks
        for index, chunk_vector in enumerate(self.chunk_vectors):

            score = self._cosine_similarity(
                query_vector,
                chunk_vector
            )

            if score > 0:
                result = self.chunks[index].copy()
                result["relevance_score"] = round(score, 4)

                results.append(result)

        # STEP 2: Rank chunks by relevance
        results.sort(
            key=lambda item: item["relevance_score"],
            reverse=True
        )

        # STEP 3: Remove repetitive sections
        diverse_results = []
        seen_sections = set()

        for result in results:

            section_key = (
                result["source"],
                result["section"]
            )

            if section_key in seen_sections:
                continue

            seen_sections.add(section_key)
            diverse_results.append(result)

            if len(diverse_results) >= max(1, top_k):
                break

        # STEP 4: Return the most relevant distinct sections
        return diverse_results
