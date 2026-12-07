
from pathlib import Path
import re


def load_policy_documents(policy_directory):
    """
    Read all Markdown policy documents and divide them into sections
    and smaller paragraphs.
    """

    policy_path = Path(policy_directory)
    documents = []

    for file_path in policy_path.glob("*.md"):

        content = file_path.read_text(encoding="utf-8")
        doc_id = file_path.stem

        # Split the document at each numbered section heading.
        sections = re.split(
            r"(?=^##\s+\d+\.?\s+)",
            content,
            flags=re.MULTILINE
        )

        for section_text in sections:

            section_match = re.match(
                r"^##\s+(\d+)\.?\s+(.+)",
                section_text
            )

            if not section_match:
                continue

            section_number = section_match.group(1)
            section_title = section_match.group(2).strip()

            section_content = section_text[
                section_match.end():
            ].strip()

            paragraphs = re.split(r"\n\s*\n", section_content)

            for paragraph in paragraphs:

                paragraph = paragraph.strip()

                if not paragraph:
                    continue

                documents.append({
                    "doc_id": doc_id,
                    "section": section_number,
                    "section_title": section_title,
                    "text": paragraph
                })

    return documents
