
import os
import json
import math
import sqlite3

from google import genai
from google.genai import types
from dotenv import load_dotenv

from knowledge_base_loader import load_documents, split_documents

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768

DB_PATH = "./vector_store_gemini.db"


# Initialize SQLite database
def get_connection():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS knowledge (
            id TEXT PRIMARY KEY,
            content TEXT NOT NULL,
            embedding TEXT NOT NULL,
            source TEXT
        )
    """)

    return conn


# Generate embeddings
def generate_embedding(text, task_type):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBEDDING_DIMENSION
        )
    )

    return response.embeddings[0].values


# Calculate cosine similarity
def cosine_similarity(vec1, vec2):

    dot_product = sum(a * b for a, b in zip(vec1, vec2))

    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))

    if magnitude1 == 0 or magnitude2 == 0:
        return 0

    return dot_product / (magnitude1 * magnitude2)


# Create knowledge index
def create_knowledge_index():

    documents = load_documents()
    chunks = split_documents(documents)

    conn = get_connection()

    try:
        for index, chunk in enumerate(chunks):

            embedding = generate_embedding(
                chunk["content"],
                "RETRIEVAL_DOCUMENT"
            )

            conn.execute("""
                INSERT OR REPLACE INTO knowledge
                (id, content, embedding, source)
                VALUES (?, ?, ?, ?)
            """, (
                f"chunk_{index}",
                chunk["content"],
                json.dumps(embedding),
                chunk["source"]
            ))

            conn.commit()

            print(f"Indexed chunk {index + 1}/{len(chunks)}")

        print(f"\nSuccessfully indexed {len(chunks)} chunks.")

    finally:
        conn.close()


# Retrieve relevant context
def retrieve_relevant_context(query, top_k=3):

    query_embedding = generate_embedding(
        query,
        "RETRIEVAL_QUERY"
    )

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT id, content, embedding, source
            FROM knowledge
        """).fetchall()

    finally:
        conn.close()

    scored_results = []

    for row in rows:

        stored_embedding = json.loads(row[2])

        score = cosine_similarity(
            query_embedding,
            stored_embedding
        )

        scored_results.append({
            "id": row[0],
            "content": row[1],
            "source": row[3],
            "score": score
        })

    scored_results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    top_results = scored_results[:top_k]

    return {
        "documents": [[item["content"] for item in top_results]],
        "metadatas": [[{"source": item["source"]} for item in top_results]],
        "distances": [[1 - item["score"] for item in top_results]]
    }


if __name__ == "__main__":

    create_knowledge_index()

    test_query = "What services does your company provide?"

    results = retrieve_relevant_context(test_query)

    print("\nRelevant knowledge:")

    for document in results["documents"][0]:
        print("\n", document)
