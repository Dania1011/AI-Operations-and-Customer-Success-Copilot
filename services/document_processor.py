
from pathlib import Path


# Locate the knowledge_base folder from the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"


def split_into_chunks(text: str, max_chars: int = 1000) -> list:
    """
    Split text into smaller chunks while preserving paragraphs.
    Long paragraphs are split into overlapping character segments.
    """

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Handle paragraphs longer than the allowed chunk size.
        if len(paragraph) > max_chars:

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            overlap = 150
            step = max_chars - overlap

            for start in range(0, len(paragraph), step):
                piece = paragraph[start:start + max_chars]
                chunks.append(piece)

            continue

        # Add paragraph if it fits in the current chunk.
        if len(current_chunk) + len(paragraph) + 2 <= max_chars:

            if current_chunk:
                current_chunk += "\n\n" + paragraph
            else:
                current_chunk = paragraph

        else:
            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def process_document(file_path: Path, max_chars: int = 1000) -> list:
    """
    Read one Markdown document and convert its sections into chunks.
    """

    content = file_path.read_text(encoding="utf-8")

    document_title = file_path.stem.replace("_", " ").title()

    sections = []
    current_heading = "Document Overview"
    current_lines = []

    for line in content.splitlines():

        if line.startswith("# "):
            document_title = line[2:].strip()

        elif line.startswith("## ") or line.startswith("### "):

            section_text = "\n".join(current_lines).strip()

            if section_text:
                sections.append((current_heading, section_text))

            current_heading = line.lstrip("#").strip()
            current_lines = []

        else:
            current_lines.append(line)

    # Save the final section.
    section_text = "\n".join(current_lines).strip()

    if section_text:
        sections.append((current_heading, section_text))

    processed_chunks = []

    for section_number, (heading, section_content) in enumerate(
        sections, start=1
    ):

        text_chunks = split_into_chunks(
            section_content,
            max_chars=max_chars
        )

        for chunk_number, chunk_text in enumerate(
            text_chunks, start=1
        ):

            processed_chunks.append({
                "chunk_id": (
                    f"{file_path.stem}-"
                    f"{section_number:02d}-"
                    f"{chunk_number:02d}"
                ),
                "document_title": document_title,
                "source": file_path.name,
                "section": heading,
                "text": chunk_text
            })

    return processed_chunks


def load_knowledge_documents(
    knowledge_dir: Path = KNOWLEDGE_BASE_DIR
) -> list:
    """
    Read all Markdown documents and return their processed chunks.
    """

    document_files = sorted(knowledge_dir.glob("*.md"))

    if not document_files:
        raise FileNotFoundError(
            f"No Markdown documents found in {knowledge_dir}"
        )

    all_chunks = []

    for file_path in document_files:

        document_chunks = process_document(file_path)

        all_chunks.extend(document_chunks)

    return all_chunks
