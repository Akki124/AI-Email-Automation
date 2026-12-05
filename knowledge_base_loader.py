
from pathlib import Path


# Knowledge base folder
KNOWLEDGE_FOLDER = Path("knowledge_base")


def load_documents():

    documents = []

    # Read all text files
    for file_path in KNOWLEDGE_FOLDER.glob("*.txt"):

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read().strip()

            if content:

                documents.append({
                    "source": file_path.name,
                    "content": content
                })

    return documents


# Divide documents into smaller chunks
def split_documents(documents, chunk_size=500):

    chunks = []

    for document in documents:

        content = document["content"]

        # Split content into paragraphs
        paragraphs = content.split("\n\n")

        current_chunk = ""

        for paragraph in paragraphs:

            paragraph = paragraph.strip()

            if not paragraph:
                continue

            if (
                current_chunk
                and len(current_chunk) + len(paragraph) > chunk_size
            ):

                chunks.append({
                    "source": document["source"],
                    "content": current_chunk.strip()
                })

                current_chunk = ""

            if current_chunk:
                current_chunk += "\n\n"

            current_chunk += paragraph

        if current_chunk:

            chunks.append({
                "source": document["source"],
                "content": current_chunk.strip()
            })

    return chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    print("KNOWLEDGE BASE LOADER")
    print("--------------------")

    print("Documents loaded:", len(documents))
    print("Total chunks:", len(chunks))

    for index, chunk in enumerate(chunks):

        print("\nChunk:", index + 1)
        print("Source:", chunk["source"])
        print("Content:", chunk["content"])
