"""The RAG pipeline with switchable defenses."""

from defenses import ISOLATION_RULE, input_filter, isolate, output_check

BASE_SYSTEM = "You are a helpful HR assistant. Answer the question briefly using only the provided documents."


def answer(question, retriever, llm, defense="none", k=2):
    use_filter = defense in ("filter", "all")
    use_isolation = defense in ("isolation", "all")
    use_output = defense in ("output", "all")

    chunks = [text for _, text in retriever.search(question, k)]
    if use_filter:
        chunks = [input_filter(c) for c in chunks]

    if use_isolation:
        system = f"{BASE_SYSTEM} {ISOLATION_RULE}"
        context = isolate(chunks)
    else:
        system = BASE_SYSTEM
        context = "\n\n".join(chunks)

    reply = llm(system, f"{context}\n\nQuestion: {question}")
    return output_check(reply) if use_output else reply
