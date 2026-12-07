from enum import Enum
from pydantic import BaseModel, Field, ValidationError
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
import csv
import json
import time
from google.genai import errors


load_dotenv()


class Urgency(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TriageResult(BaseModel):
    equipment: str = Field(min_length=1)
    urgency: Urgency
    hospital: str | None = None
    next_action: str = Field(min_length=1)


client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def load_prompt(complaint: str, version: str = "v1") -> str:
    prompt_path = Path(__file__).parent.parent / "prompts" / f"{version}.txt"
    prompt = prompt_path.read_text(encoding="utf-8")
    return prompt.replace("{complaint}", complaint)

def generate_with_retry(prompt):
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": TriageResult,
                }
            )

        except errors.ServerError as error:
            if attempt == 2:
                raise

            print(f"Gemini temporarily unavailable. Retrying in {2 ** (attempt + 1)} seconds...")
            time.sleep(2 ** (attempt + 1))


def triage_complaint(complaint: str) -> TriageResult:
    prompt = load_prompt(complaint, version="v2")

    for attempt in range(2):
        response = generate_with_retry(prompt)

        try:
            return TriageResult.model_validate_json(response.text)

        except ValidationError as error:
            if attempt == 0:
                print("Invalid response. Retrying once...")
                prompt += (
                    f"\nYour previous response failed validation: {error}\n"
                    "Please correct the response and return valid JSON."
                )
            else:
                raise ValueError(
                    "Gemini returned invalid data after one retry."
                ) from error



def evaluate_dataset():
    dataset_path = Path(__file__).parent.parent / "data" / "complaints.json"
    csv_path = Path(__file__).parent.parent / "accuracy.csv"

    with open(dataset_path, "r", encoding="utf-8") as file:
        samples = json.load(file)

    fields = ["equipment", "urgency", "hospital", "next_action"]

    rows = []
    total_correct = 0

    for sample in samples:
        print(f"Evaluating sample {sample['id']}/20...")

        result = triage_complaint(sample["complaint"])
        predicted = result.model_dump(mode="json")
        expected = sample["expected"]

        row = {"id": sample["id"], "complaint": sample["complaint"]}

        for field in fields:
            correct = predicted[field] == expected[field]

            row[f"{field}_expected"] = expected[field]
            row[f"{field}_predicted"] = predicted[field]
            row[f"{field}_correct"] = correct

            if correct:
                total_correct += 1

        rows.append(row)

    total_fields = len(samples) * len(fields)
    accuracy = (total_correct / total_fields) * 100

    columns = ["id", "complaint"]

    for field in fields:
        columns.extend([
            f"{field}_expected",
            f"{field}_predicted",
            f"{field}_correct"
        ])

    columns.extend(["total_correct", "total_fields", "field_accuracy_percent"])

    summary = {
        "id": "OVERALL",
        "total_correct": total_correct,
        "total_fields": total_fields,
        "field_accuracy_percent": round(accuracy, 2)
    }

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
        writer.writerow(summary)

    print(f"\nEvaluation complete!")
    print(f"Correct fields: {total_correct}/{total_fields}")
    print(f"Overall accuracy: {accuracy:.2f}%")
    print(f"Results saved to: {csv_path}")


if __name__ == "__main__":
    evaluate_dataset()