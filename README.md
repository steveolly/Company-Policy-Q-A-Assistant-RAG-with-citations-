
# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers questions using the supplied company policy documents.

The application was developed as a project assessment to demonstrate document ingestion, semantic search, information retrieval, local language model integration, REST API development, source citations, and refusal handling.

The assistant is designed to answer questions using the available company policies. When the documents do not contain the requested information, it returns a refusal instead of inventing an answer.

## 1. Project Features

- Loads and processes company policy documents written in Markdown.
- Splits policy documents into sections for retrieval.
- Generates document embeddings using Sentence Transformers.
- Uses cosine similarity to retrieve relevant policy sections.
- Uses a locally running language model to generate answers.
- Provides citations containing document IDs, section numbers, and source quotations.
- Refuses questions that cannot be answered from the supplied policy documents.
- Exposes a REST API through FastAPI.
- Includes an evaluation script for testing the assistant against 15 questions.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API development |
| Sentence Transformers | Text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| NumPy | Similarity calculations |
| Ollama | Local language model runtime |
| Qwen 2.5 (1.5B) | Local answer generation model |
| Pydantic | Request validation |
| Uvicorn | ASGI server |

The application uses a local language model through Ollama. It does not require an OpenAI API key.

## 3. Project Structure

```text
company_policy_qa_assistant/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── rag.py
│   ├── ingestion.py
│   ├── llm.py
│   └── config.py
│
├── evaluation/
│   ├── test_questions.csv
│   └── results.csv
│
├── policies/
│   ├── 01_annual_leave_policy.md
│   ├── 02_sick_leave_policy.md
│   ├── 03_remote_and_hybrid_work_policy.md
│   ├── 04_business_travel_policy.md
│   ├── 05_expense_reimbursement_policy.md
│   ├── 06_it_equipment_and_security_policy.md
│   ├── 07_learning_and_development_policy.md
│   ├── 08_parental_leave_policy.md
│   ├── 09_code_of_conduct_gifts_policy.md
│   └── 10_working_hours_and_overtime_policy.md
│
├── scripts/
│   └── run_evaluation.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── API_CONTRACT.md
├── README.md
├── requirements.txt
└── candidate_pack_README.md
```

## 4. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Ollama installed on the computer.
- Git (for cloning the repository).

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd company_policy_qa_assistant
```

### Step 2: Create a virtual environment

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Download the local language model

Install Ollama from:

https://ollama.com/

Then download the model:

```bash
ollama pull qwen2.5:1.5b
```

Make sure Ollama is running before starting the application.

The language model is accessed through Ollama's local API:

```text
http://localhost:11434/api/generate
```

The Sentence Transformers embedding model is:

```text
all-MiniLM-L6-v2
```

It is downloaded automatically when the retriever is initialized for the first time.

## 5. Running the Application

From the project root directory, activate the virtual environment and run:

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

### Health Check

Send a GET request to:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Ask a Question

Send a POST request to:

```text
http://127.0.0.1:8000/ask
```

Request body:

```json
{
  "question": "How many days of annual leave do I get after my probation ends?"
}
```

Example response:

```json
{
  "question": "How many days of annual leave do I get after my probation ends?",
  "answered": true,
  "answer": "The employee gets 20 working days of annual leave after completing probation.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "3",
      "quote": "Full-time employees receive 20 working days of paid annual leave per calendar year after completing probation."
    }
  ]
}
```

### Unsupported Questions

If the requested information is not available in the supplied policy documents, the assistant returns:

```json
{
  "question": "What percentage of my salary does the company contribute to my pension?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

## 6. System Architecture and Design Decisions

### Document Ingestion and Chunking

The application loads the supplied Markdown policy documents from the `policies/` directory.

Documents are separated into individual numbered sections using their Markdown headings.

This approach keeps related policy information together and allows the retriever to return specific sections instead of searching through entire documents.

The ingestion process successfully loaded 48 sections from the 10 supplied policy documents.

### Embedding Model

The project uses:

`all-MiniLM-L6-v2`

This Sentence Transformers model converts policy sections and user questions into numerical vector representations called embeddings.

These embeddings allow the application to compare the meaning of a question with the content of policy sections.

### Retrieval Method

The application uses cosine similarity to measure the similarity between the question embedding and policy section embeddings.

The retriever ranks the sections by similarity and returns the most relevant results.

The configured retrieval approach uses a top-k value of 3 and a similarity threshold of 0.38 in the RAG answer path.

### Answer Generation

The retrieved policy sections are passed to the locally running Qwen 2.5 (1.5B) model through Ollama.

The model is instructed to:

- Answer using the supplied policy information.
- Avoid inventing unsupported policy details.
- Provide a clear and concise response.
- Use the available source information when generating answers.
- Refuse questions when the supplied policies do not contain the answer.

The application also uses deterministic handling for selected question patterns where direct policy rules can provide a more reliable response.

This creates a hybrid approach combining semantic retrieval, local language model generation, and selected rule-based answers.

### Citations

Answered questions include citations containing:

- `doc_id`: The policy filename without the `.md` extension.
- `section`: The numbered policy section.
- `quote`: Text taken from the source policy.

Questions that are refused return an empty citations list.

### Refusal Handling

The assistant is designed not to guess when information is missing.

If the policy documents do not contain the requested information, it responds:

"The policy documents do not contain information about this."

This is particularly important for questions involving policies that were not included in the supplied documents.

## 7. Evaluation

The application was evaluated using 15 questions covering information contained in the policy documents and information deliberately absent from them.

The evaluation script was executed using:

```bash
python scripts/run_evaluation.py
```

The generated results were saved to:

```text
evaluation/results.csv
```

### Evaluation Summary

| Evaluation outcome | Number |
|---|---:|
| Correct answers | 9 |
| Partially correct answers | 3 |
| Incorrect answers | 0 |
| Correct refusals | 3 |
| Wrong refusals | 0 |
| Total questions | 15 |

### Evaluation Observations

- The assistant successfully answered all 12 questions for which relevant policy information was available.
- The assistant correctly refused all 3 questions whose answers were absent from the supplied documents.
- Some answers were partially correct because they omitted additional eligibility details or important qualifications.
- Some generated responses included unnecessary citations from sections that were not directly relevant to the question.
- The assistant handled questions requiring information from more than one policy document, such as training repayment and unused annual leave.

The outcomes in `results.csv` were manually reviewed against the supplied policy documents.

## 8. Limitations and Future Improvements

### Current Limitations

1. **Citation precision:** Some responses include additional citations that do not directly support the answer.
2. **Answer completeness:** Some answers omit important qualifications, such as employee eligibility conditions.
3. **Retrieval accuracy:** Semantic similarity does not always guarantee that the most relevant section will be selected.
4. **Model limitations:** The small local language model may occasionally produce incomplete or less precise responses.
5. **Rule-based handling:** Selected questions use deterministic patterns, which may not cover every possible way a user can phrase a question.

### Future Improvements

- Improve citation selection so that only directly relevant policy sections are returned.
- Improve retrieval using reranking and better query processing.
- Introduce more comprehensive answer validation.
- Expand evaluation with additional questions and alternative phrasings.
- Improve handling of questions that require combining several policy sections.
- Add automated tests for API validation, retrieval, citations, and refusal behaviour.
- Consider a more capable language model where hardware resources allow.

## 9. Security and Privacy

The project uses a locally running language model through Ollama rather than sending policy questions to an external hosted AI API.

Environment files and virtual environments should not be committed to the repository.

The `.env` file is excluded through `.gitignore`.

## 10. Conclusion

The Company Policy Q&A Assistant demonstrates how Retrieval-Augmented Generation can be used to build a question-answering system grounded in company policy documents.

It combines document ingestion, semantic retrieval, local language model generation, source citations, refusal handling, and REST API development.

The evaluation shows that the system can retrieve and answer questions from the supplied documents while correctly refusing questions that cannot be supported by the available information.
