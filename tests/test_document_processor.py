
from services.document_processor import load_knowledge_documents


print("\nKNOWLEDGE BASE DOCUMENT PROCESSING")
print("-----------------------------------")

chunks = load_knowledge_documents()

print("Total chunks generated:", len(chunks))

print("\nDOCUMENT SOURCES")
sources = sorted(set(chunk["source"] for chunk in chunks))

for source in sources:
    print("-", source)

print("\nFIRST 5 CHUNKS")

for chunk in chunks[:5]:

    print("\nChunk ID:", chunk["chunk_id"])
    print("Document:", chunk["document_title"])
    print("Section:", chunk["section"])
    print("Source:", chunk["source"])
    print("Content:", chunk["text"][:250])

print("\nVALIDATION")
assert len(sources) == 5, "Expected exactly 5 knowledge documents"
assert len(chunks) > 5, "Expected multiple chunks"
assert all(chunk["text"] for chunk in chunks)
assert all(chunk["source"] for chunk in chunks)
assert all(chunk["section"] for chunk in chunks)

print("PASS: All 5 documents were processed.")
print("PASS: Multiple text chunks were generated.")
print("PASS: Chunk metadata is available.")

print("\nDOCUMENT PROCESSING COMPLETED")
