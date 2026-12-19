# MedLens AI – AI-Powered Medical Lab Report Understanding System

MedLens AI is an intelligent medical lab report understanding system designed to help users read and understand their laboratory test results in simple language. It uses multiple AI agents to extract test information, identify abnormal values, explain medical terms, and prepare users for their doctor visits.

The system aims to make medical reports easier to understand while encouraging users to discuss their results with qualified healthcare professionals.

## Project Overview

Understanding medical laboratory reports can be difficult for people without a medical background. Reports often contain technical terms, numerical values, units, and reference ranges that users may find confusing.

MedLens AI addresses this problem through a multi-agent AI workflow. Each agent performs a specific task, working together to provide a clear and organized explanation of the uploaded report.

## Main Objectives

- Make medical laboratory reports easier to understand.
- Extract important test information from uploaded reports.
- Identify low, normal, and high test values using the reference ranges provided in the report.
- Explain medical terms in simple English and Urdu.
- Help users prepare useful questions for their doctor.
- Store reports and their results securely.
- Provide users with access to their previous reports.

## Key Features

- **Medical Report Upload:** Upload medical laboratory reports in PDF format.
- **Report Text Extraction:** Extract readable text from uploaded reports.
- **AI-Powered Analysis:** Process reports through multiple specialized AI agents.
- **Test Result Identification:** Extract test names, values, units, and reference ranges.
- **Risk Flagging:** Identify low, normal, high, or unknown results based on the report's own reference ranges.
- **Simple Explanations:** Explain laboratory tests in easy-to-understand language.
- **Urdu and English Support:** Generate explanations in English or Urdu.
- **Doctor Visit Preparation:** Prepare helpful questions and a summary for doctor appointments.
- **Report History:** Allow users to access previously saved reports.
- **Cloud Database:** Store report information and analysis results using Supabase.
- **PDF Export:** Generate a downloadable doctor-preparation summary.

## Multi-Agent AI Architecture

MedLens AI uses a multi-agent architecture in which each agent has a separate responsibility.

### 1. Reader Agent

The Reader Agent extracts important information from the uploaded medical report, including:

- Test names
- Test values
- Units
- Reference ranges
- Reported flags, when available

### 2. Risk Flagger Agent

The Risk Flagger Agent compares extracted test values with the reference ranges provided in the report.

It categorizes results as:

- Low
- Normal
- High
- Unknown

It does not independently diagnose medical conditions.

### 3. Explainer Agent

The Explainer Agent explains laboratory test results in simple language. It helps users understand what a test generally measures and why a result may need discussion with a healthcare professional.

It supports English and Urdu explanations.

### 4. Doctor-Prep Agent

The Doctor-Prep Agent prepares:

- A summary of the analyzed results
- Relevant questions to ask a doctor
- Important points to discuss during an appointment

Its purpose is to help users have a more informed conversation with their healthcare professional.

## System Workflow

```mermaid
flowchart TD
    A[User Uploads Medical Report] --> B[Report Text Extraction]
    B --> C[Reader Agent]
    C --> D[Risk Flagger Agent]
    D --> E[Explainer Agent]
    E --> F[Doctor-Prep Agent]
    F --> G[Results Dashboard]
    G --> H[Save Report and Results in Supabase]
    G --> I[Download Doctor Preparation Summary]
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| AI Model | Groq API |
| AI Model Used | openai/gpt-oss-120b |
| AI Architecture | Multi-Agent System |
| Database | Supabase |
| Authentication | Supabase Authentication |
| File Storage | Supabase Storage |
| PDF Processing | PyPDF |
| PDF Generation | ReportLab |
| Data Processing | Pandas |
| Development Environment | Google Colab / VS Code |
| Version Control | Git and GitHub |

## Project Structure

```text
MedLens/
│
├── app.py
├── config.py
├── groq_client.py
├── pipeline.py
├── supabase_store.py
├── report_parser.py
├── utils.py
├── requirements.txt
│
└── agents/
    ├── __init__.py
    ├── reader_agent.py
    ├── risk_flagger_agent.py
    ├── explainer_agent.py
    └── doctor_prep_agent.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/MedLens.git
```

### 2. Open the Project Directory

```bash
cd MedLens
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Secrets

MedLens AI requires API credentials to connect with Groq and Supabase.

For Streamlit Community Cloud, add the following secrets through the application's settings:

```toml
GROQ_API_KEY = "your_groq_api_key"
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_anon_or_publishable_key"
```

For local development, configure these values using your environment or Streamlit secrets.

**Important:** Never upload API keys, passwords, or private credentials to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will start locally and provide a URL to access the interface.

## Supabase Database

MedLens AI uses Supabase for cloud-based data storage and authentication.

The database includes the following main tables:

- **reports:** Stores report information, uploaded report text, ownership, and upload details.
- **test_results:** Stores extracted laboratory test names, values, units, reference ranges, and result status.
- **explanations:** Stores generated explanations and their selected language.
- **doctor_prep:** Stores doctor-preparation summaries and suggested questions.

### Security

- Supabase Authentication is used for user sessions.
- Row Level Security (RLS) protects user-specific records.
- User access is controlled through authenticated user IDs.
- Medical reports are stored in a private storage bucket.
- The application uses an anonymous authentication flow where configured.

## Project Limitations

- MedLens AI is an informational system, not a medical diagnosis tool.
- AI-generated explanations may not always be completely accurate.
- Result classification depends on the reference ranges available in the uploaded report.
- Poor-quality or unreadable PDF files may affect text extraction.
- Users should consult qualified healthcare professionals before making medical decisions.

## Future Improvements

- Support for additional medical report formats.
- Improved extraction accuracy for scanned reports.
- More detailed report comparison features.
- Enhanced multilingual support.
- Improved AI response validation.
- Additional privacy and security improvements.

## Medical Disclaimer

MedLens AI is developed for educational and informational purposes only. It does not provide medical diagnoses, treatment recommendations, or prescriptions. The information generated by the system should not replace professional medical advice. Always consult a qualified healthcare professional for the interpretation of laboratory results and medical decisions.

---

**MedLens AI – Making Medical Lab Reports Easier to Understand.**
