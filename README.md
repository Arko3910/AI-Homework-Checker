# AI Homework Grader

An LLM-assisted grading tool for teachers. It scores student answers from 0 to 100, explains the score and suggests improvements, either one answer at a time or for a whole class from a CSV file, and exports the results as a PDF report.

**Live demo:** [huggingface.co/spaces/Arko3910/home_work_checker](https://huggingface.co/spaces/Arko3910/home_work_checker)

## Features

- **Single answer grading:** question, student answer and an optional model answer
- **Bulk grading:** upload a CSV with `question`, `student_answer` and optional `model_answer` columns
- **Structured output:** the model returns JSON (score, strengths, mistakes, improvements, feedback); responses are parsed defensively and scores are clamped to 0–100
- **Reporting:** results table in the interface and a downloadable PDF

## Tech stack

Groq (Llama 3.1 8B Instant) · Pandas · FPDF · Gradio

## Run locally

```bash
git clone https://github.com/Arko3910/AI-Homework-Checker.git
cd AI-Homework-Checker
pip install -r requirements.txt
export GROQ_API_KEY=...
python app.py
```

## CSV format

| question | student_answer | model_answer (optional) |
|---|---|---|
| What is photosynthesis? | Plants make food using sunlight. | Plants convert light, water and CO₂ into glucose and oxygen. |

## Notes

Scores are a teaching aid; a teacher should review them before they are shared with students.

## Author

Built by [Asifuzzaman Arko](https://github.com/Arko3910)
