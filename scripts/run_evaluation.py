
import csv
import json
import urllib.request
import urllib.error
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

QUESTIONS_FILE = BASE_DIR / "evaluation" / "test_questions.csv"
RESULTS_FILE = BASE_DIR / "evaluation" / "results.csv"

API_URL = "http://127.0.0.1:8000/ask"


def ask_question(question):
    """Send a question to the Policy Q&A API."""

    data = json.dumps({"question": question}).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        return {
            "question": question,
            "answered": False,
            "answer": f"HTTP Error {error.code}: {error.read().decode('utf-8')}",
            "citations": [],
            "error": True
        }

    except Exception as error:
        return {
            "question": question,
            "answered": False,
            "answer": f"Request failed: {error}",
            "citations": [],
            "error": True
        }


def run_evaluation():

    if not QUESTIONS_FILE.exists():
        print(f"Questions file not found: {QUESTIONS_FILE}")
        return

    results = []

    with open(QUESTIONS_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            question_id = row["id"]
            question = row["question"]

            print(f"\nTesting Question {question_id}: {question}")

            response = ask_question(question)

            citations = ";".join(
                f"{citation['doc_id']}#{citation['section']}"
                for citation in response.get("citations", [])
            )

            if response.get("error"):
                outcome = "incorrect"
                notes = "API request failed."

            else:
                # Outcomes will be reviewed and classified manually.
                outcome = "pending"
                notes = "Awaiting manual evaluation."

            results.append({
                "id": question_id,
                "question": question,
                "answered": response.get("answered", False),
                "answer": response.get("answer", ""),
                "citations": citations,
                "outcome": outcome,
                "notes": notes
            })

            print("Answered:", response.get("answered"))
            print("Answer:", response.get("answer"))

    fieldnames = [
        "id",
        "question",
        "answered",
        "answer",
        "citations",
        "outcome",
        "notes"
    ]

    with open(RESULTS_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 50)
    print("EVALUATION COMPLETED")
    print("=" * 50)
    print(f"Questions tested: {len(results)}")
    print(f"Results saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    run_evaluation()
