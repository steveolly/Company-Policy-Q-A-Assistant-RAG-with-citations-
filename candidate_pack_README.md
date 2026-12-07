# Candidate Pack — Project 1: Company Policy Q&A Assistant

All content is FICTIONAL. Kestrel Nova Ltd is not a real company.

## Project Files

- `policies/` — Contains 10 company policy documents in Markdown format.
- `test_questions.csv` — Contains 15 questions to run the assistant against. Some questions can be answered using the supplied policies, while others cannot. The assistant must demonstrate how it handles both types.
- `API_CONTRACT.md` — Defines the exact request and response format required for the `POST /ask` endpoint, as well as the required format for `results.csv`.

## Important Assessment Information

The API contract must be followed exactly because the evaluators will run the service and test it using their own script.

The assistant must answer questions using the supplied company policy documents and provide citations to support its answers.

When the policy documents do not contain the requested information, the assistant must refuse to answer rather than guess.

## Project Objective

Build a Company Policy Q&A Assistant using Retrieval-Augmented Generation (RAG).

The assistant should allow employees to ask questions about company policies and receive accurate answers supported by relevant policy citations.

## Expected Evaluation

The assistant must be tested against all 15 supplied questions.

The evaluation should report:
- Correct answers.
- Correct refusals.
- Incorrect or incomplete answers.
- Questions that should have been refused but were answered.
- Questions that were incorrectly refused.

## Submission Expectations

Follow the supplied project brief and API contract when preparing the final repository and submission.
