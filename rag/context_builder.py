
from rag.retriever import retrieve_relevant_context


def build_email_context(email_content):
    """
    Retrieve relevant company knowledge
    based on the incoming email.
    """

    results = retrieve_relevant_context(
        email_content,
        top_k=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No relevant company information found."

    context = "\n\n".join(documents)

    return context

from rag.retriever import retrieve_relevant_context


def build_email_context(email_content):
    """
    Retrieve relevant company knowledge
    based on the incoming email.
    """

    results = retrieve_relevant_context(
        email_content,
        top_k=3
    )

    documents = results["documents"][0]

    if not documents:
        return "No relevant company information found."

    context = "\n\n".join(documents)

    return context
