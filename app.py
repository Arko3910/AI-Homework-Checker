import os
import time
import json
import gradio as gr
import pandas as pd
from fpdf import FPDF
from io import BytesIO
from groq import Groq

# -------------------------
# CONFIG
# -------------------------
GROQ_MODEL = "llama-3.1-8b-instant"
CALL_PAUSE = 0.6  # prevent API throttling

# -------------------------
# Groq Client Loader
# -------------------------
def get_groq_client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("Missing GROQ_API_KEY. Add it in HF Space Secrets.")
    return Groq(api_key=key)

# -------------------------
# Prompt Builder
# -------------------------
def build_grading_prompt(question, student_answer, model_answer=None):
    ma_section = f"Model Answer:\n\"\"\"\n{model_answer}\n\"\"\"\n" if model_answer else ""

    return f"""
You are an expert teacher grading a student's homework.

{ma_section}

Question:
\"\"\"{question}\"\"\"

Student Answer:
\"\"\"{student_answer}\"\"\"

Return JSON ONLY with keys:
- score: integer 0–100
- feedback: short constructive feedback
- improvements: list of EXACTLY 2 actionable improvements
- teacher_note: short internal note for teachers

JSON ONLY — no extra text.
""".strip()

# -------------------------
# JSON Parser
# -------------------------
def safe_parse_json(text):
    try:
        return json.loads(text)
    except:
        s = text.find("{")
        e = text.rfind("}")
        if s != -1 and e != -1:
            try:
                return json.loads(text[s:e+1])
            except:
                return None
    return None

# -------------------------
# Grade a Single Answer
# -------------------------
def grade_single(question, student_answer, model_answer=None):
    client = get_groq_client()
    prompt = build_grading_prompt(question, student_answer, model_answer)

    try:
        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role":"user","content":prompt}],
            temperature=0.2,
            max_tokens=400,
        )
        raw = resp.choices[0].message.content
        parsed = safe_parse_json(raw)

        if parsed is None:
            return {
                "score": None,
                "feedback": raw,
                "improvements": [],
                "teacher_note": "JSON parsing failed"
            }

        score = parsed.get("score")
        try:
            score = int(float(score))
            score = max(0, min(100, score))
        except:
            score = None

        return {
            "score": score,
            "feedback": parsed.get("feedback",""),
            "improvements": parsed.get("improvements",[]),
            "teacher_note": parsed.get("teacher_note",""),
        }

    except Exception as e:
        return {
            "score": None,
            "feedback": f"Error: {e}",
            "improvements": [],
            "teacher_note": "API error"
        }

# -------------------------
# Bulk CSV Grader
# -------------------------
def grade_csv(file_obj):
    if file_obj is None:
        return None, "Upload a CSV first.", None

    try:
        df = pd.read_csv(file_obj.name)
    except Exception as e:
        return None, f"CSV Load Error: {e}", None

    if "question" not in df.columns or "student_answer" not in df.columns:
        return None, "CSV must contain: question, student_answer (model_answer optional)", None

    results = []
    for _, row in df.iterrows():
        q = str(row["question"])
        sa = str(row["student_answer"])
        ma = str(row["model_answer"]) if "model_answer" in df.columns else None

        res = grade_single(q, sa, ma)

        results.append({
            **row.to_dict(),
            "score": res["score"],
            "feedback": res["feedback"],
            "improvement_1": res["improvements"][0] if len(res["improvements"])>0 else "",
            "improvement_2": res["improvements"][1] if len(res["improvements"])>1 else "",
            "teacher_note": res["teacher_note"],
        })

        time.sleep(CALL_PAUSE)

    final_df = pd.DataFrame(results)
    pdf_bytes = create_pdf(final_df)

    return final_df, f"Graded {len(final_df)} students.", pdf_bytes

# -------------------------
# PDF Generator
# -------------------------
def create_pdf(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for _, row in df.iterrows():
        pdf.set_font("Arial", "B", 12)
        pdf.multi_cell(0, 7, f"Question: {row['question']}")

        pdf.set_font("Arial", "", 11)
        pdf.multi_cell(0, 6, f"Student Answer: {row['student_answer']}")
        pdf.multi_cell(0, 6, f"Score: {row['score']}")
        pdf.multi_cell(0, 6, f"Feedback: {row['feedback']}")
        pdf.ln(5)

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer.read()

# -------------------------
# Single UI Grader Wrapper
# -------------------------
def grade_single_ui(q, sa, ma):
    res = grade_single(q, sa, ma if ma else None)
    improvements = "\n".join(res["improvements"])
    return res["score"], res["feedback"], improvements, res.get("teacher_note","")

# -------------------------
# UI CSS — 10 Minute School Style (RED + BLACK)
# -------------------------
UI_CSS = """
<style>

body, .gradio-container {
    background-color: #111111 !important; /* Matte Black */
    color: #E6E6E6 !important; /* Soft White Text */
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
}

/* HEADINGS */
h1, h2, h3, label {
    color: #D94350 !important; /* Soft Red */
    font-weight: 800 !important;
}

/* BUTTONS */
.gr-button, button {
    background-color: #D94350 !important; /* Soft Red */
    color: #E6E6E6 !important;
    border-radius: 10px !important;
    padding: 12px !important;
    border: 1px solid #EA5A67 !important; /* Accent Red Border */
}
.gr-button:hover, button:hover {
    background-color: #EA5A67 !important; /* Accent Red */
    transform: scale(1.05);
}

/* TEXT INPUTS */
textarea, input, .gr-textbox {
    background-color: #1A1A1A !important; /* Surface Grey-Black */
    color: #E6E6E6 !important;
    border: 1px solid #D94350 !important; 
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* FILE UPLOAD AREA */
.gr-file, .gr-file * {
    color: #E6E6E6 !important;
}
.gr-file {
    background-color: #1A1A1A !important;
    border: 2px dashed #D94350 !important;
}
.gr-file:hover {
    border-color: #EA5A67 !important;
}

/* DATAFRAME */
.gr-dataframe {
    background-color: #1A1A1A !important;
    color: #E6E6E6 !important;
    border: 1px solid #D94350 !important;
}
.gr-dataframe thead tr {
    background-color: #D94350 !important; 
    color: #111111 !important; 
    font-weight: bold !important;
}
.gr-dataframe tbody tr {
    background-color: #111111 !important;
    color: #E6E6E6 !important;
    border-bottom: 1px solid #1A1A1A !important;
}

/* PANELS */
.gr-box, .gr-panel {
    background-color: #1A1A1A !important;
    border: 1px solid #D94350 !important;
    border-radius: 12px !important;
}

</style>
"""

# -------------------------
# Build UI (NO css argument)
# -------------------------
def build_app():
    with gr.Blocks(title="AI Homework Grader") as demo:
        gr.HTML(UI_CSS)

        gr.Markdown("<h1 style='text-align:center;'>AI Homework Grader + Feedback Generator</h1>")
        gr.Markdown("<p style='text-align:center;color:#FF7070;'>Automated teacher assistant — grade faster, teach smarter.</p>")

        with gr.Row():
            with gr.Column(scale=1):
                csv_in = gr.File(label="Upload CSV")
                grade_btn = gr.Button("Grade Entire CSV")

                status = gr.Textbox(label="Status", interactive=False)

                gr.Markdown("<h3>Single Answer Grader</h3>")
                q_in = gr.Textbox(label="Question")
                sa_in = gr.Textbox(label="Student Answer")
                ma_in = gr.Textbox(label="Optional Model Answer")

                single_btn = gr.Button("Grade Single Answer")
                single_score = gr.Number(label="Score")
                single_feedback = gr.Textbox(label="Feedback")
                single_improvements = gr.Textbox(label="Improvements")
                single_note = gr.Textbox(label="Teacher Note")

            with gr.Column(scale=2):
                results_df = gr.Dataframe(value=None, interactive=False)
                pdf_out = gr.File(label="Download PDF", interactive=False)

        def grade_csv_action(f):
            try:
                df, msg, pdf_bytes = grade_csv(f)
            except Exception as e:
                return None, f"Error: {e}", None

            temp_path = "/tmp/report.pdf"
            if pdf_bytes:
                with open(temp_path, "wb") as f2:
                    f2.write(pdf_bytes)

            return df, msg, temp_path

        grade_btn.click(
            fn=grade_csv_action,
            inputs=[csv_in],
            outputs=[results_df, status, pdf_out]
        )

        single_btn.click(
            fn=grade_single_ui,
            inputs=[q_in, sa_in, ma_in],
            outputs=[single_score, single_feedback, single_improvements, single_note]
        )

    return demo


app = build_app()

if __name__ == "__main__":
    app.launch(server_port=7860, ssr_mode=False)
