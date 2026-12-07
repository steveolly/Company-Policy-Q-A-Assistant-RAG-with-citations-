
from app.rag import PolicyRetriever

retriever = PolicyRetriever("policies")

question = (
    "The company paid NGN 300,000 for my certification. "
    "If I resign 8 months after finishing it, what do I owe, "
    "and what happens to my unused annual leave?"
)

results = retriever.retrieve(question, top_k=10)

for result in results:

    print("\nDocument:", result["doc_id"])
    print("Section:", result["section"])
    print("Similarity:", round(result["score"], 4))
    print("Text:", result["text"])
