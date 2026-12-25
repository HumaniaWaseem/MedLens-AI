
# MedLens AI
\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python">   \<img src="[https://img.shields.io/badge/Streamlit-App-red?style=for-the-badge&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-App-red?style=for-the-badge\&logo=streamlit\&logoColor=white)" alt="Streamlit">   \<img src="[https://img.shields.io/badge/Groq-AI-orange?style=for-the-badge](https://img.shields.io/badge/Groq-AI-orange?style=for-the-badge)" alt="Groq AI">   \<img src="[https://img.shields.io/badge/Supabase-Database-green?style=for-the-badge&logo=supabase&logoColor=white](https://img.shields.io/badge/Supabase-Database-green?style=for-the-badge\&logo=supabase\&logoColor=white)" alt="Supabase">   \<img src="[https://img.shields.io/badge/Multi--Agent-AI-purple?style=for-the-badge](https://img.shields.io/badge/Multi--Agent-AI-purple?style=for-the-badge)" alt="Multi-Agent AI"> \</p>

\<p align="center">   \<b>AI-powered laboratory report understanding through specialized multi-agent AI.\</b> \</p>

\<p align="center">
&#x20; Upload a laboratory report, extract important test information, understand result status,
&#x20; receive simple explanations, and prepare useful questions for a doctor visit.
\</p>

\<p align="center">
&#x20; \<a href="[https://medlens24.streamlit.app/](https://medlens24.streamlit.app/)">
&#x20;   \<b>Live Demo\</b>
&#x20; \</a>
\</p>

---

## About MedLens AI

MedLens AI is an intelligent medical laboratory report understanding system designed to make complex laboratory reports easier to understand.

The system combines **Streamlit, Python, Groq AI, specialized AI agents, PDF processing, and Supabase** to transform uploaded laboratory reports into clear and organized information.

It is designed for **educational and informational purposes only** and does not provide medical diagnosis or treatment recommendations.

### AI-Powered Medical Lab Report Understanding System

MedLens AI is an intelligent medical laboratory report understanding system designed to help users read and understand their laboratory test results in simple and accessible language.

It uses a **multi-agent AI workflow** to extract test information, identify result status, explain medical terms, and prepare users for discussions with healthcare professionals.

> **Educational & Informational Use Only:** MedLens AI does not provide medical diagnosis, treatment, prescriptions, or replace professional medical advice.

---

## Project Overview

Understanding medical laboratory reports can be difficult for people without a medical background. Reports often contain technical terms, numerical values, units, and reference ranges that may be confusing.

MedLens AI addresses this problem through a **multi-agent AI workflow**, where each specialized agent performs a specific task to produce clear and organized results.

---

## Main Objectives

- Make medical laboratory reports easier to understand.
- Extract important test information from uploaded reports.
- Identify low, normal, and high values using the reference ranges provided in the report.
- Explain medical terms in simple English and Urdu.
- Help users prepare useful questions for their doctor.
- Store reports and analysis results securely.
- Provide users with access to previously saved reports.

---

## Key Features

| Feature | Description |
|---|---|
| Medical Report Upload | Upload laboratory reports in PDF format |
| Text Extraction | Extract readable information from uploaded reports |
| AI-Powered Analysis | Analyze reports using specialized AI agents |
| Test Identification | Extract test names, values, units, and reference ranges |
| Risk Flagging | Identify Low, Normal, High, or Unknown results |
| Simple Explanations | Explain laboratory tests in easy language |
| English & Urdu | Generate explanations in English or Urdu |
| Doctor Preparation | Generate summaries and useful questions |
| Report History | Access previously saved reports |
| Supabase Storage | Store reports and analysis results |
| PDF Export | Generate downloadable doctor-preparation summaries |

---

# Multi-Agent AI Architecture

MedLens AI uses a multi-agent architecture where each agent has a dedicated responsibility.

## 1. Reader Agent

The Reader Agent extracts important information from the uploaded medical report.

### Responsibilities

- Test names
- Test values
- Units
- Reference ranges
- Reported flags
- Different report formats

## 2. Risk Flagger Agent

The Risk Flagger Agent compares extracted test values with the reference ranges provided in the report.

### Result Categories

- Low
- Normal
- High
- Unknown

The agent does not independently diagnose medical conditions.

## 3. Explainer Agent

The Explainer Agent converts technical laboratory information into simple, understandable language.

It explains:

- What a laboratory test generally measures
- What the reported result means in context
- Why a result may need discussion with a healthcare professional

The agent supports **English and Urdu** explanations.

## 4. Doctor-Prep Agent

The Doctor-Prep Agent helps users prepare for their medical appointments.

It generates:

- A summary of analyzed results
- Important points to discuss
- Relevant questions to ask a doctor
- Helpful information for the appointment

---

# System Workflow

The complete MedLens AI workflow is:

**Upload Report → Extract Text → Reader Agent → Risk Flagger → Explainer → Doctor-Prep → Final Results → Supabase**


---

# Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| AI API | Groq API |
| AI Model | `openai/gpt-oss-120b` |
| AI Architecture | Multi-Agent System |
| Database | Supabase |
| Authentication | Supabase Authentication |
| File Storage | Supabase Storage |
| PDF Processing | PyPDF |
| PDF Generation | ReportLab |
| Data Processing | Pandas |
| Development | Google Colab / VS Code |
| Version Control | Git & GitHub |

---

# Project Structure

```text
MedLens-AI/
│
├── agents/
│   ├── __init__.py
│   ├── reader_agent.py
│   ├── risk_flagger_agent.py
│   ├── explainer_agent.py
│   └── doctor_prep_agent.py
│
├── fonts/
│
├── app.py
├── config.py
├── groq_client.py
├── pipeline.py
├── report_parser.py
├── supabase_store.py
├── utils.py
├── requirements.txt
└── README.md
```

### Core Files

- **`app.py`** — Main Streamlit application and user interface.
- **`pipeline.py`** — Coordinates the multi-agent analysis workflow.
- **`groq_client.py`** — Handles communication with the Groq AI API.
- **`report_parser.py`** — Processes uploaded laboratory report content.
- **`supabase_store.py`** — Handles Supabase database and storage operations.
- **`config.py`** — Application configuration.
- **`utils.py`** — Supporting utility functions.
- **`agents/`** — Contains the specialized AI agents.

---

# Supabase Integration

MedLens AI uses Supabase for authentication, cloud storage, and saving analysis results.

### Main Data Areas

**Reports**
- Report information
- Uploaded report text
- User ownership
- Upload details

**Test Results**
- Test names
- Values
- Units
- Reference ranges
- Result status

**Explanations**
- Generated explanations
- Selected language

**Doctor Preparation**
- Summary
- Suggested questions
- Important discussion points

---

# Security

The application uses Supabase-based security mechanisms to protect user information.

- Supabase Authentication
- User-specific records
- Row Level Security (RLS)
- Private report storage
- Secure application secrets
- User ownership of stored data

> API keys, passwords, and private credentials should never be committed to GitHub.

---

# Installation & Setup

## 1. Clone the Repository

```bash
git clone https://github.com/HumaniaWaseem/MedLens-AI.git
```

## 2. Open the Project

```bash
cd MedLens-AI
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure Secrets

For Streamlit Community Cloud, add:

```toml
GROQ_API_KEY = "your_groq_api_key"
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_anon_or_publishable_key"
```

For local development, configure these values using environment variables or Streamlit secrets.

## 5. Run the Application

```bash
streamlit run app.py
```

---

# Limitations

- MedLens AI is an informational system, not a diagnostic tool.
- AI-generated explanations may not always be completely accurate.
- Classification depends on the reference ranges available in the uploaded report.
- Poor-quality or unreadable PDF files may affect extraction.
- Users should consult qualified healthcare professionals before making medical decisions.

---

# Future Improvements

- Support for additional medical report formats.
- Improved extraction for scanned reports.
- Report comparison and history analysis.
- Enhanced multilingual support.
- Improved AI response validation.
- Additional privacy and security improvements.

---

# Live Demo

**MedLens AI:**  
https://medlens24.streamlit.app/

---

# Medical Disclaimer

MedLens AI is developed for **educational and informational purposes only**.

It does not provide medical diagnoses, treatment recommendations, prescriptions, or professional medical advice.

The information generated by the system should not replace consultation with a qualified healthcare professional. Always discuss laboratory results and medical concerns with an appropriate healthcare professional.

---

## MedLens AI

**Making Medical Lab Reports Easier to Understand.**

Built with Python, Streamlit, Groq AI, Multi-Agent Architecture, and Supabase.
