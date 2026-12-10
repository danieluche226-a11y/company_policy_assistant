import csv
import json
import urllib.error
import urllib.request
from pathlib import Path

QUESTIONS = [
    (1, "How many days of annual leave do I get after my probation ends?", "correct"),
    (2, "How many unused leave days can I carry over into next year, and when do I have to use them?", "correct"),
    (3, "When do I need a medical certificate for sick leave?", "correct"),
    (4, "Which days am I expected to be in the office?", "correct"),
    (5, "How far in advance do I need to request an international trip?", "correct"),
    (6, "What is the deadline for submitting an expense claim?", "correct"),
    (7, "I lost my work laptop. What should I do?", "correct"),
    (8, "What is my yearly budget for training and courses?", "correct"),
    (9, "How much paternity leave do I get?", "correct"),
    (10, "A supplier sent me a gift worth NGN 25,000. Can I keep it?", "correct"),
    (11, "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?", "correct"),
    (12, "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?", "correct"),
    (13, "What percentage of my salary does the company contribute to my pension?", "correct_refusal"),
    (14, "Can I bring my dog to the office?", "correct_refusal"),
    (15, "What is the vesting schedule for employee stock options?", "correct_refusal"),
]

def post_question(question):
    body = json.dumps({"question": question}).encode()
    request = urllib.request.Request(
        "http://127.0.0.1:8000/ask",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=55) as response:
        return json.loads(response.read().decode())

def main():
    rows = []
    for qid, question, expected in QUESTIONS:
        try:
            result = post_question(question)
            answered = str(result["answered"]).lower()
            citations = ";".join(
                f'{c["doc_id"]}#{c["section"]}' for c in result["citations"]
            )
            outcome = expected
            notes = ""
            if expected == "correct" and not result["answered"]:
                outcome = "wrong_refusal"
                notes = "The supplied policies contain relevant information, but the API refused."
            elif expected == "correct_refusal" and result["answered"]:
                outcome = "missed_refusal"
                notes = "The supplied policy set does not cover this topic, but the API answered."
            rows.append({
                "id": qid,
                "question": question,
                "answered": answered,
                "answer": result["answer"],
                "citations": citations,
                "outcome": outcome,
                "notes": notes,
            })
        except Exception as exc:
            rows.append({
                "id": qid, "question": question, "answered": "",
                "answer": "", "citations": "", "outcome": "incorrect",
                "notes": f"API request failed: {type(exc).__name__}: {exc}",
            })

    output = Path("results.csv")
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["id", "question", "answered", "answer", "citations", "outcome", "notes"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {output.resolve()}")
    print("Preliminary outcome counts (review answer quality and citation text before submission):")
    for label in ["correct", "correct_refusal", "partially_correct", "incorrect", "wrong_refusal", "missed_refusal"]:
        print(f"{label}: {sum(row['outcome'] == label for row in rows)}")

if __name__ == "__main__":
    main()
