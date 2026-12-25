# MedLens AI

### AI-Powered Medical Lab Report Understanding System

MedLens AI is a multi-agent AI application that helps users understand medical laboratory reports in simple and accessible language.

The system extracts laboratory test information, evaluates results using the reference ranges provided in the report, explains medical terms, and prepares users for conversations with healthcare professionals.

> **Educational & Informational Use Only:** MedLens AI does not provide medical diagnosis, treatment, prescriptions, or replace professional medical advice.

---

## Project Overview

Medical laboratory reports often contain technical terminology, numerical values, units, and reference ranges that can be difficult to understand without a medical background.

MedLens AI simplifies this process by using a **multi-agent AI architecture**, where each specialized agent performs a specific task.

### The Problem

```text
Medical Laboratory Report
          │
          ▼
 ┌─────────────────────┐
 │ Technical Terms     │
 │ Numerical Values    │
 │ Units & Ranges      │
 │ Report Flags        │
 └──────────┬──────────┘
            │
            ▼
     Difficult to Understand
```

### The MedLens AI Approach

```text
                 MEDICAL REPORT
                       │
                       ▼
              ┌─────────────────┐
              │ Text Extraction │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  Reader Agent   │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ Risk Flagger    │
              │     Agent       │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ Explainer Agent │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ Doctor-Prep     │
              │     Agent       │
              └────────┬────────┘
                       │
                       ▼
             Patient-Friendly Results
```

---

# Key Features

| Feature | Description |
|---|---|
| Medical PDF Upload | Upload laboratory reports in PDF format |
| Text Extraction | Extract readable information from reports |
| AI Analysis | Analyze reports using multiple specialized AI agents |
| Test Identification | Extract test names, values, units and reference ranges |
| Risk Flagging | Categorize results as Low, Normal, High or Unknown |
| Simple Explanations | Explain laboratory tests in understandable language |
| English & Urdu | Generate explanations in English or Urdu |
| Doctor Preparation | Generate summaries and questions for doctor visits |
| Report History | Access previously saved reports |
| Supabase Storage | Securely store reports and analysis results |
| PDF Export | Generate downloadable doctor-preparation summaries |

---

# Multi-Agent AI Architecture

MedLens AI divides the analysis process into specialized agents.

```text
                         ┌──────────────────────┐
                         │   Uploaded PDF       │
                         │   Medical Report     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   Report Parser      │
                         │   Text Extraction    │
                         └──────────┬───────────┘
                                    │
                                    ▼
                    ┌──────────────────────────────┐
                    │        Reader Agent          │
                    │                              │
                    │ Test Name                    │
                    │ Value                         │
                    │ Unit                          │
                    │ Reference Range               │
                    │ Reported Flags                │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │      Risk Flagger Agent      │
                    │                              │
                    │ Low                          │
                    │ Normal                       │
                    │ High                         │
                    │ Unknown                      │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       Explainer Agent        │
                    │                              │
                    │ Simple Explanation            │
                    │ English / Urdu                │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │      Doctor-Prep Agent       │
                    │                              │
                    │ Summary                      │
                    │ Important Points             │
                    │ Doctor Questions             │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       Final Results          │
                    │                              │
                    │ Patient-Friendly Information │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                         ┌──────────────────────┐
                         │      Supabase        │
                         │ Reports & Results    │
                         └──────────────────────┘
```

---

# AI Agents

## 1. Reader Agent

The Reader Agent extracts structured information from the uploaded laboratory report.

### Responsibilities

- Test names
- Test values
- Units
- Reference ranges
- Reported flags
- Handling different report formats

```text
PDF Report
    │
    ▼
Reader Agent
    │
    ├── Test Name
    ├── Value
    ├── Unit
    ├── Reference Range
    └── Report Flag
```

---

## 2. Risk Flagger Agent

The Risk Flagger Agent evaluates extracted test values against the **reference ranges provided in the report**.

```text
             Test Value
                  │
                  ▼
        ┌───────────────────┐
        │ Compare with      │
        │ Reference Range   │
        └─────────┬─────────┘
                  │
        ┌─────────┼─────────┐
        ▼         ▼         ▼
       LOW      NORMAL     HIGH
        │         │         │
        └─────────┼─────────┘
                  │
                  ▼
              UNKNOWN
          if range unavailable
```

The agent does **not** independently diagnose medical conditions.

---

## 3. Explainer Agent

The Explainer Agent converts technical laboratory information into simple language.

### Output

```text
Medical Test
     │
     ▼
Simple Explanation
     │
     ├── English
     │
     └── Urdu
```

The goal is to help users understand what a test generally measures and why a result may be worth discussing with a healthcare professional.

---

## 4. Doctor-Prep Agent

The Doctor-Prep Agent helps users prepare for a medical appointment.

```text
Analyzed Results
       │
       ▼
┌─────────────────────────┐
│     Doctor-Prep Agent   │
└────────────┬────────────┘
             │
       ┌─────┼─────┐
       ▼     ▼     ▼
   Summary  Key   Questions
            Points  for Doctor
```

It generates:

- A summary of analyzed results
- Important points to discuss
- Relevant questions for the doctor
- Doctor-visit preparation information

---

# Complete System Workflow

```text
┌───────────────┐
│ Upload Report │
└───────┬───────┘
        │
        ▼
┌───────────────────┐
│ Extract PDF Text  │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│   Reader Agent    │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Test Information  │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Risk Flagger      │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Explainer Agent   │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Doctor-Prep Agent │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Final AI Results  │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Supabase Storage  │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ User Report View  │
└───────────────────┘
```

---

# System Architecture

```text
                         USER
                          │
                          ▼
                ┌──────────────────┐
                │    Streamlit     │
                │   Application    │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │    app.py        │
                │ Application UI   │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │    Pipeline      │
                │ Agent Orchestration│
                └────────┬─────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
     Reader Agent   Risk Flagger    Explainer
          │              │              │
          └──────────────┼──────────────┘
                         │
                         ▼
                 Doctor-Prep Agent
                         │
                         ▼
                 Final AI Response
                         │
                         ▼
                ┌──────────────────┐
                │     Supabase     │
                ├──────────────────┤
                │ Authentication   │
                │ Database         │
                │ Storage          │
                └──────────────────┘
```

---

# Data Flow

```text
                    USER
                     │
                     ▼
              Upload PDF Report
                     │
                     ▼
               Text Extraction
                     │
                     ▼
              AI Agent Pipeline
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
       Tests       Risks    Explanations
          │          │          │
          └──────────┼──────────┘
                     ▼
               Doctor Prep
                     │
                     ▼
              Final Analysis
                     │
                     ▼
                 Supabase
                     │
                     ▼
              Saved Report
```

---

# Supabase Data Architecture

MedLens AI uses Supabase for authentication, database storage and report-related data.

```text
                         SUPABASE
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
 ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
 │   reports   │     │test_results │     │explanations │
 └─────────────┘     └─────────────┘     └─────────────┘
        │                   │                   │
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                            ▼
                    ┌─────────────┐
                    │ doctor_prep │
                    └─────────────┘
```

### Main Data Areas

**reports**
- Report information
- Uploaded report text
- User ownership
- Upload details

**test_results**
- Test names
- Values
- Units
- Reference ranges
- Result status

**explanations**
- Generated explanations
- Selected language
- Explanation data

**doctor_prep**
- Doctor-preparation summary
- Suggested questions
- Important discussion points

---

# Technology Stack

| Category | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| AI API | Groq API |
| AI Model | `openai/gpt-oss-120b` |
| AI Architecture | Multi-Agent System |
| Database | Supabase |
| Authentication | Supabase Authentication |
| Storage | Supabase Storage |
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

### Core Components

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit application |
| `pipeline.py` | Coordinates the AI agent workflow |
| `groq_client.py` | Handles Groq AI communication |
| `report_parser.py` | Processes uploaded report content |
| `supabase_store.py` | Handles Supabase data operations |
| `config.py` | Application configuration |
| `utils.py` | Supporting utility functions |
| `agents/` | Specialized AI agents |
| `requirements.txt` | Project dependencies |

---

# Installation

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

## 4. Configure Environment Secrets

The application requires Groq and Supabase credentials.

For Streamlit Community Cloud, configure the following secrets:

```toml
GROQ_API_KEY = "your_groq_api_key"
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_anon_or_publishable_key"
```

For local development, use environment variables or Streamlit secrets.

> Never commit API keys, passwords, tokens, or private credentials to GitHub.

## 5. Run the Application

```bash
streamlit run app.py
```

---

# Security

MedLens AI is designed with user data privacy in mind.

### Security Measures

```text
                User
                 │
                 ▼
        Supabase Authentication
                 │
                 ▼
          Authenticated User
                 │
                 ▼
        User-Specific Records
                 │
                 ▼
       Row Level Security (RLS)
                 │
                 ▼
        Protected Supabase Data
```

The project uses:

- Supabase Authentication
- User-specific access control
- Row Level Security
- Private report storage
- Secure application secrets
- User ownership of stored records

---

# Language Support

MedLens AI supports:

```text
                User Language
                     │
              ┌──────┴──────┐
              ▼             ▼
           English         Urdu
              │             │
              └──────┬──────┘
                     ▼
              AI Explanation
```

Users can select their preferred language for explanations.

---

# Why Multi-Agent AI?

Instead of asking a single AI model to perform every task, MedLens AI separates responsibilities between specialized agents.

```text
Single AI Approach
        │
        ▼
 One model does everything
        │
        ▼
Less specialized workflow


MedLens AI
        │
        ▼
┌─────────────────────────┐
│ Specialized AI Agents   │
├─────────────────────────┤
│ Reader                  │
│ Risk Flagger            │
│ Explainer               │
│ Doctor-Prep             │
└────────────┬────────────┘
             │
             ▼
      Organized Analysis
```

This architecture makes the workflow more structured and easier to maintain, test and improve.

---

# Limitations

MedLens AI has several limitations:

- It is an informational system, not a diagnostic system.
- AI-generated explanations may not always be completely accurate.
- Result classification depends on the reference ranges provided in the report.
- Poor-quality or scanned PDFs may affect extraction accuracy.
- Medical decisions should not be made based solely on AI-generated information.

---

# Future Improvements

Planned improvements include:

- Support for additional medical report formats
- Improved OCR for scanned reports
- Report-to-report comparison
- Expanded multilingual support
- Improved AI response validation
- More advanced privacy and security controls
- Improved extraction accuracy
- Enhanced report analytics

---

# Live Demo

Try the deployed MedLens AI application:

**https://medlens24.streamlit.app/**

---

# Project Purpose

MedLens AI was developed as an educational software engineering project demonstrating the integration of:

```text
Artificial Intelligence
        +
Multi-Agent Systems
        +
Natural Language Processing
        +
Document Processing
        +
Cloud Database
        +
Authentication
        +
Web Application Development
```

The project combines these technologies into one practical application focused on making complex laboratory information easier to understand.

---

# Medical Disclaimer

MedLens AI is developed for **educational and informational purposes only**.

It does not provide medical diagnoses, treatment recommendations, prescriptions, or professional medical advice.

AI-generated information should not be used as a substitute for consultation with a qualified healthcare professional.

Always discuss laboratory results and medical concerns with an appropriate healthcare professional.

---

## MedLens AI

**Making Medical Lab Reports Easier to Understand.**

Built with Python, Streamlit, Groq AI, Multi-Agent Architecture and Supabase.
