# API Contract — Company Policy Q&A Assistant

All content is FICTIONAL. Kestrel Nova Ltd is not a real company.

## 1. Overview

Build a small assistant that answers employee questions using only the supplied company policy documents.

The assistant must:
- Answer using information found in the policy documents.
- Include citations for every factual answer.
- Refuse to answer when the documents do not contain the required information.
- Never invent policy information.
- Expose a REST API.

## 2. Service Requirements

- The service must listen on port `8000` by default.
- The port must be configurable through an environment variable.
- All requests and responses must use JSON.
- Each request must return within 60 seconds.
- No user interface is required.

## 3. Health Check

### Endpoint

`GET /health`

### Expected response

HTTP status: `200 OK`

```json
{
  "status": "ok"
}
```

## 4. Ask Endpoint

### Endpoint

`POST /ask`

### Request body

```json
{
  "question": "How many days of annual leave do I get?"
}
```

### Input validation

- `question` is required.
- It must be a string.
- It must contain between 1 and 1000 characters.

Invalid requests must return HTTP `422` or `400` with an error response:

```json
{
  "error": "A short error message"
}
```

## 5. Answered Response

When the policy documents contain enough information to answer the question, return HTTP `200 OK`:

```json
{
  "question": "How many days of annual leave do I get?",
  "answered": true,
  "answer": "Full-time employees receive 20 working days of paid annual leave per calendar year after probation.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "3",
      "quote": "Full-time employees are entitled to 20 working days of paid annual leave per calendar year after probation."
    }
  ]
}
```

### Citation requirements

- `doc_id` must be the policy filename without the `.md` extension.
- `section` must be the top-level heading section number, represented as a string.
- `quote` must be copied exactly from the source policy document.
- Markdown symbols and extra spaces are ignored by the automated checker.
- Every factual claim in the answer must be supported by a citation.
- If multiple policy documents are used, cite each relevant document.
- Only cite information that was actually used to answer the question.

## 6. Refused Response

If the policy documents do not contain enough information to answer the question, return HTTP `200 OK`:

```json
{
  "question": "What percentage of my salary does the company contribute to my pension?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

Refusal rules:
- Do not guess or invent policy information.
- Do not use outside knowledge to fill gaps.
- A refused answer must have an empty citations array.
- An answered response must contain at least one citation.

## 7. Error Handling

### Invalid input

For a missing, empty, or excessively long question, return HTTP `422` or `400`:

```json
{
  "error": "A short error message"
}
```

### Internal errors

If an internal error occurs, such as a model provider becoming unavailable, return HTTP `500` with an error JSON response.

Technical failures must never be disguised as correct policy refusals.

## 8. Security Requirements

- Do not commit API keys, tokens, passwords, or other secrets to the repository.
- Read secrets from environment variables.
- Include a `.env.example` file showing the required configuration variables.
- Keep the actual `.env` file out of Git.
- Do not include secrets anywhere in Git history.

If no external API is used, document the relevant configuration in the README.

## 9. Evaluation Requirements

Run the assistant against all 15 questions in `test_questions.csv`.

Create `results.csv` with these columns:

| Column | Description |
|---|---|
| `id` | Test question ID |
| `question` | Original test question |
| `answered` | Boolean value returned by the API |
| `answer` | Assistant's answer |
| `citations` | Semicolon-separated citations in `doc_id#section` format |
| `outcome` | Evaluation result |
| `notes` | Explanation of any issue |

### Allowed outcome values

- `correct`
- `partially_correct`
- `incorrect`
- `correct_refusal`
- `wrong_refusal`
- `missed_refusal`

### Outcome definitions

- `correct`: The answer is accurate and supported by the policies.
- `partially_correct`: The answer is partly accurate but misses important information.
- `incorrect`: The answer is wrong or unsupported.
- `correct_refusal`: The assistant correctly refuses because the policies do not contain the answer.
- `wrong_refusal`: The assistant refuses even though the policies contain the answer.
- `missed_refusal`: The assistant answers a question even though the policies do not contain the answer.

For every outcome other than `correct` or `correct_refusal`, explain the problem in the `notes` column.

## 10. Final Deliverables

The Git repository must contain:

1. A runnable `POST /ask` API service.
2. A README with setup instructions, models used, design choices, and evaluation summary.
3. An evaluation script.
4. A `results.csv` containing all 15 test questions and their outcomes.
5. A summary of correct answers, correct refusals, and failures.

Optional deliverables:
- A 1–2 page write-up discussing failures, improvements, and limitations.
- A 2–3 minute demonstration video showing the service starting and answering terminal questions.

The service must be easy to run using a small number of commands documented in the README.
