
import numpy as np
from sentence_transformers import SentenceTransformer

from app.ingestion import load_policy_documents


class PolicyRetriever:

    def __init__(self, policy_directory, model_name="all-MiniLM-L6-v2"):

        # Load policy documents
        self.documents = load_policy_documents(policy_directory)

        if not self.documents:
            raise ValueError("No policy documents were loaded.")

        # Load the embedding model
        self.model = SentenceTransformer(model_name)

        # Extract the text from each document chunk
        texts = [doc["text"] for doc in self.documents]

        # Convert all policy chunks into embeddings
        self.document_embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def retrieve(self, question, top_k=5):

        # Convert the user's question into an embedding
        question_embedding = self.model.encode(
            question,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Calculate similarity scores
        similarity_scores = np.dot(
            self.document_embeddings,
            question_embedding
        )

        # Get the indexes of the most relevant chunks
        top_indexes = np.argsort(similarity_scores)[::-1][:top_k]

        results = []

        for index in top_indexes:

            document = self.documents[index].copy()
            document["score"] = float(similarity_scores[index])

            results.append(document)

        return results
