
from app.rag import PolicyRetriever
from app.llm import generate_answer


retriever = PolicyRetriever("policies")

question = "How many days of annual leave do I get after probation?"

documents = retriever.retrieve(question, top_k=5)

answer = generate_answer(question, documents)

print("\nQuestion:", question)
print("\nAnswer:", answer)
