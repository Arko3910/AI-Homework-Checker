---
title: Home Work Checker
emoji: 🔥
colorFrom: yellow
colorTo: pink
sdk: gradio
sdk_version: 6.0.2
app_file: app.py
pinned: false
short_description: this project is for teachers who need a helping hand
---

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference

AI Homework Grader + Feedback Generator

Automated Teacher Assistant powered by Groq and Gradio

This project is an AI-driven Homework Grader designed to evaluate student answers, generate scores, and produce personalized feedback similar to a human teacher. It works with PDF files, images, and text inputs. The system performs text extraction, automated grading, and feedback generation using a fast large language model from Groq.

Features

Upload PDF, image, or text files.

Automatic text extraction using PyMuPDF and Tesseract OCR.

AI-based scoring powered by Groq LLaMA 3.1 models.

Generates strengths, mistakes, improvements, and teacher-style feedback.

Summary table output for easy reviewing.

Clean UI designed with light red, black, and grey, inspired by the 10 Minute School design theme.

Fully optimized for Hugging Face Spaces with secure API key handling.

Tech Stack
Component	Purpose
Gradio	Frontend UI
Groq LLaMA 3.1	AI grading and feedback
PyMuPDF (fitz)	PDF text extraction
Pillow (PIL)	Image processing
Tesseract OCR	Extracts text from images
Python	Core backend
Hugging Face Secrets	Secure API key management
Installation (Local)

Clone the project:

git clone <your-repo-url>
cd project-folder


Install dependencies:

pip install -r requirements.txt


Add your Groq API key by creating a .env file:

GROQ_API_KEY=your_key_here


Run the application:

python app.py

Deploying on Hugging Face Spaces

Create a Gradio Space.

Upload the following files:

app.py

requirements.txt

README.md

Go to the Space’s Settings section.

Open Repository Secrets.

Add the key:

GROQ_API_KEY = your_groq_key_here


The app will build and launch automatically.

Project Structure
├── app.py               Main application file
├── requirements.txt     Project dependencies
├── README.md            Documentation
└── answers.csv          (Optional sample data)

How It Works
Step 1: File Upload

User uploads a file in PDF, image, or text format. Gradio processes the file and sends it to the backend.

Step 2: Text Extraction

The system identifies the file type:

PDF files are processed using PyMuPDF to extract text from each page.

Image files (PNG, JPG, JPEG) are processed using Tesseract OCR.

Text files are read directly.

All extracted text is cleaned and normalized.

Step 3: AI Grading with Groq

The extracted text is passed into the Groq LLaMA 3.1 model:

model = "llama-3.1-8b-instant"


The system prompts the model to output:

Numerical score

Strengths

Mistakes

Improvement advice

Final teacher-style feedback

The model response is parsed safely, with fallback handling for formatting inconsistencies.

Step 4: Displaying Results

The UI presents:

Status message

Teacher Feedback (long-form summary)

A structured table containing score, strengths, mistakes, and improvements

The UI uses a custom light-red and black theme matching the 10 Minute School style guide.

Example Output

Student Answer:
“Photosynthesis is how plants produce food using sunlight.”

AI Score:
4/5

Teacher Feedback:
“You correctly explained the role of sunlight but missed carbon dioxide, water, and oxygen release. Include these concepts for a complete answer.”
