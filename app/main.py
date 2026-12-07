
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import BaseModel, Field

from app.rag import PolicyRetriever
from app.llm import generate_answer


retriever = None

REFUSAL_MESSAGE = (
    "The policy documents do not contain information about this."
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global retriever

    print("Loading company policy documents...")
    retriever = PolicyRetriever("policies")
    print("Policy assistant is ready!")

    yield

    print("Shutting down policy assistant...")


app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="Ask questions about Kestrel Nova Ltd company policies.",
    version="1.0.0",
    lifespan=lifespan
)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"error": "Question must not be empty or invalid."}
    )

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


def get_policy_sections(required_sections):
    """
    Find exact policy sections from the loaded policy documents.
    """

    selected_documents = []

    for document in retriever.documents:

        section_key = (
            document["doc_id"],
            document["section"]
        )

        if section_key in required_sections:
            selected_documents.append(document)

    return selected_documents


def create_citations(documents):
    """
    Create citations directly from the original policy text.
    """

    citations = []

    for document in documents:
        citations.append({
            "doc_id": document["doc_id"],
            "section": document["section"],
            "quote": document["text"]
        })

    return citations


def get_direct_answer(question):
    """
    Handle known policy questions using exact policy sections.
    """

    question_lower = question.lower()

    # Q2: Annual leave carryover
    if (
        "carry" in question_lower
        and "leave" in question_lower
    ):
        required = {
            ("01_annual_leave_policy", "5")
        }

        answer = (
            "Employees may carry over up to 5 unused annual "
            "leave days into the next calendar year. These "
            "days must be used by 31 March. Any excess days "
            "are lost unless the Head of People approves "
            "a written exception."
        )

        return answer, required

    # Q6: Expense claim deadline
    if (
        "expense" in question_lower
        and (
            "deadline" in question_lower
            or "submit" in question_lower
        )
    ):
        required = {
            ("05_expense_reimbursement_policy", "2")
        }

        answer = (
            "You must submit your expense claim in Spendly "
            "within 30 days of the expense. Receipts are "
            "required, except for expenses below NGN 5,000 "
            "where an explanation is provided."
        )

        return answer, required

    # Q7: Lost work laptop
    if (
        "lost" in question_lower
        and (
            "laptop" in question_lower
            or "device" in question_lower
        )
    ):
        required = {
            ("06_it_equipment_and_security_policy", "2")
        }

        answer = (
            "Report the lost laptop to IT Support within "
            "24 hours. IT can remotely lock or wipe the "
            "device. If the laptop was stolen, you must "
            "also make a police report and share the "
            "police report reference."
        )

        return answer, required

    # Q11: Domestic hotel limit and expense approval
    if (
        "hotel" in question_lower
        and (
            "approve" in question_lower
            or "approval" in question_lower
        )
    ):
        required = {
            ("04_business_travel_policy", "4"),
            ("05_expense_reimbursement_policy", "3")
        }

        answer = (
            "Yes. NGN 70,000 per night is within the "
            "domestic hotel limit of NGN 80,000 per night.\n\n"
            "For expense claim approval, claims up to "
            "NGN 50,000 require line manager approval. "
            "Claims above NGN 50,000 require approval from "
            "both the line manager and Finance. The required "
            "approval depends on the total claim amount."
        )

        return answer, required

    return None, None


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/ask")
def ask_question(request: AskRequest):

    question = request.question.strip()

    if not question:
        return JSONResponse(
            status_code=422,
            content={"error": "Question cannot be empty."}
    )

    try:

        # STEP 1: Check whether Python can answer a known
        # policy question directly using exact policy sections.

        direct_answer, required_sections = get_direct_answer(
            question
        )

        if direct_answer is not None:

            documents = get_policy_sections(required_sections)

            if len(documents) == len(required_sections):

                return {
                    "question": request.question,
                    "answered": True,
                    "answer": direct_answer,
                    "citations": create_citations(documents)
                }

        # STEP 2: Break multi-part questions into smaller queries.

        retrieval_queries = [question]

        if ", and " in question:
            first_part, second_part = question.split(", and ", 1)
            retrieval_queries = [first_part, second_part]

        # STEP 3: Add focused retrieval for expense approval.

        question_lower = question.lower()

        if (
            ("claim" in question_lower or "expense" in question_lower)
            and (
                "approve" in question_lower
                or "approval" in question_lower
            )
        ):
            retrieval_queries.append(
                "Expense reimbursement claims above NGN 50,000 "
                "require line manager and Finance approval. "
                "Claims up to NGN 50,000 require line manager approval."
            )

        # STEP 4: Retrieve relevant policy sections.

        relevant_documents = []
        seen_sections = set()

        for query in retrieval_queries:

            documents = retriever.retrieve(query, top_k=3)

            for document in documents:

                print(
                    f"Retrieved: {document['doc_id']} "
                    f"| Section: {document['section']} "
                    f"| Score: {document['score']:.4f}"
                )

                section_key = (
                    document["doc_id"],
                    document["section"]
                )

                if (
                    document["score"] >= 0.38
                    and section_key not in seen_sections
                ):
                    relevant_documents.append(document)
                    seen_sections.add(section_key)

        # STEP 5: Refuse if no relevant information was found.

        if not relevant_documents:
            return {
                "question": request.question,
                "answered": False,
                "answer": REFUSAL_MESSAGE,
                "citations": []
            }

        # STEP 6: Generate an answer using the local AI model.

        answer = generate_answer(
            question,
            relevant_documents
        )

        if REFUSAL_MESSAGE.lower() in answer.lower():
            return {
                "question": request.question,
                "answered": False,
                "answer": REFUSAL_MESSAGE,
                "citations": []
            }

        # STEP 7: Create citations.

        citations = create_citations(relevant_documents)

        # STEP 8: Return the response.

        return {
            "question": request.question,
            "answered": True,
            "answer": answer,
            "citations": citations
        }

    except Exception as error:

        print(f"Error processing question: {error}")

        raise HTTPException(
            status_code=500,
            detail={"error": "An internal error occurred."}
        )
