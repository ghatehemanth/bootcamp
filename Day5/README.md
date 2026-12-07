# Day 5 – Hospital Equipment Complaint Triager

## Overview

A Gemini-powered complaint triage system that converts free-text hospital equipment complaints into structured JSON. The output is validated using Pydantic and includes equipment name, urgency, hospital, and recommended next action.

## Features

- **Structured output:** Generates JSON with `equipment`, `urgency`, `hospital`, and `next_action`.
- **Pydantic validation:** Ensures the generated response follows the expected schema.
- **Retry handling:** Retries invalid structured output once and handles temporary Gemini server errors.
- **Prompt versioning:** Maintains separate v1 and v2 prompts.
- **Few-shot prompting:** Uses three examples to guide the model's responses.
- **Dataset evaluation:** Tests the system against 20 equipment complaints.

## Project Structure

```text
Day5/
├── data/
│   └── complaints.json
├── prompts/
│   ├── v1.txt
│   └── v2.txt
├── src/
│   └── triager.py
├── accuracy_v1.csv
├── accuracy.csv
├── check_accuracy.py
├── .env
├── .gitignore
├── pyproject.toml
└── README.md
```

## Technologies Used

- Python 3.12
- Google Gemini API
- Pydantic
- python-dotenv
- uv

## Setup and Execution

Install dependencies from the project workspace:

```powershell
uv sync
```

Add your Gemini API key to the `.env` file:

```text
GEMINI_API_KEY=your_api_key
```

Run the triager and evaluation:

```powershell
uv run python src/triager.py
```

The evaluation results are saved to `accuracy.csv`.

Calculate normalized objective accuracy:

```powershell
uv run python check_accuracy.py
```

## Evaluation Results

The system was evaluated using 20 equipment complaints. Three objectively measurable fields were scored using normalized exact matching.

| Field | v1 | Final v2 |
|---|---:|---:|
| Equipment | 95% | 95% |
| Urgency | 90% | 90% |
| Hospital | 100% | 100% |
| **Overall objective accuracy** | **95%** | **95%** |

Overall accuracy: **57 correct fields out of 60**.

The `next_action` field was assessed qualitatively rather than through exact string matching because multiple recommendations can be equally valid.

## Prompt Improvements

Version 2 introduced:
- More consistent equipment naming instructions.
- Clearer urgency classification guidelines.
- More specific and actionable recommendations.
- Additional patient-safety constraints.
- Instructions against inventing technical fixes or giving direct patient-care procedures.

The safety-focused prompt changes maintained objective accuracy while improving recommendations in several critical-equipment scenarios.

## Limitations

- Evaluation was performed on a relatively small dataset of 20 complaints.
- Recommendation quality was assessed qualitatively rather than using a formal scoring system.
- Some recommendations may still omit important safety considerations. For example, an oxygen concentrator failure may require explicitly considering an alternative oxygen source.
- Results may vary between Gemini API calls.

## Key Learnings

- Generating and validating structured JSON using Pydantic.
- Using Gemini's structured output capabilities.
- Few-shot prompting and prompt versioning.
- Implementing retry handling for invalid outputs and temporary API errors.
- Evaluating model accuracy using a test dataset.
- Understanding prompt injection and patient-safety considerations in AI systems.