\<div align="center">

# MedLens AI

### AI-Powered Medical Lab Report Understanding System

**Understand your laboratory reports in simple, accessible language.**

\<p>   \<a href="[https://medlens24.streamlit.app/](https://medlens24.streamlit.app/)">     \<img src="[https://img.shields.io/badge/Live%20Demo-MedLens%20AI-2ea44f?style=for-the-badge](https://img.shields.io/badge/Live%20Demo-MedLens%20AI-2ea44f?style=for-the-badge)" alt="Live Demo"/>   \</a>   \<img src="[https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python"/>   \<img src="[https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge\&logo=streamlit\&logoColor=white)" alt="Streamlit"/>   \<img src="[https://img.shields.io/badge/Generative%20AI-111827?style=for-the-badge](https://img.shields.io/badge/Generative%20AI-111827?style=for-the-badge)" alt="Generative AI"/>   \<img src="[https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white](https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge\&logo=supabase\&logoColor=white)" alt="Supabase"/> \</p>

\</div>

---

## About

**MedLens AI** is an AI-powered medical laboratory report understanding system designed to help users read and understand their laboratory test results in simple language.

The system uses a **multi-agent AI architecture** to extract test information, identify result status using the reference ranges provided in the report, explain laboratory terms, and prepare users for conversations with healthcare professionals.

MedLens AI is designed as an **educational and informational tool**. It does not provide medical diagnoses, treatment recommendations, or prescriptions.

---

## Why MedLens AI?

Medical laboratory reports often contain technical terms, numerical values, units, and reference ranges that can be difficult to understand without a medical background.

MedLens AI helps simplify this information by transforming a laboratory report into an organized and easy-to-understand analysis.

### The system helps users:

- Understand important test information
- Identify low, normal, high, or unknown results
- Understand laboratory terms in simple language
- Receive explanations in English or Urdu
- Prepare questions for a doctor visit
- Access previously saved reports
- Export a doctor-preparation summary as a PDF

---

## Key Features

| Feature                | Description                                                    |
| ---------------------- | -------------------------------------------------------------- |
| Medical Report Upload  | Upload laboratory reports in PDF format                        |
| Report Text Extraction | Extract readable information from uploaded reports             |
| AI-Powered Analysis    | Process reports through specialized AI agents                  |
| Test Identification    | Extract test names, values, units, and reference ranges        |
| Risk Flagging          | Compare results with the report's own reference ranges         |
| Simple Explanations    | Explain laboratory tests in easy-to-understand language        |
| English & Urdu         | Support explanations in English and Urdu                       |
| Doctor Preparation     | Generate useful questions and a summary for doctor discussions |
| Report History         | Access previously saved reports                                |
| Cloud Database         | Store report and analysis information using Supabase           |
| PDF Export             | Generate a downloadable doctor-preparation summary             |

---

## Multi-Agent AI Architecture

MedLens AI divides the analysis process into specialized AI agents.

```text
                    Medical Lab Report
                            |
                            v
                    Report Processing
                            |
                            v
                    +---------------+
                    |  Reader Agent |
                    +---------------+
                            |
                            v
                    Extracted Results
                            |
              +-------------+-------------+
              |                           |
              v                           v
      +---------------+           +----------------+
      | Risk Flagger  |           | Explainer Agent|
      +---------------+           +----------------+
              |                           |
              +-------------+-------------+
                            |
                            v
                  Doctor-Prep Agent
                            |
                            v
                 Final Patient-Friendly
                       Understanding
                            |
                            v
                       Supabase
```

### 1. Reader Agent

Extracts important information from the uploaded report:

- Test names
- Test values
- Units
- Reference ranges
- Reported flags, when available

### 2. Risk Flagger Agent

Compares extracted test values with the reference ranges provided in the report.

Results are categorized as:

- Low
- Normal
- High
- Unknown

The agent does **not independently diagnose medical conditions**.

### 3. Explainer Agent

Provides simple explanations of laboratory tests and helps users understand what a test generally measures and why a result may need discussion with a healthcare professional.

Supports:

- English
- Urdu

### 4. Doctor-Prep Agent

Generates:

- A summary of analyzed results
- Relevant questions to ask a doctor
- Important points to discuss during an appointment

Its purpose is to help users have a more informed conversation with their healthcare professional.

---

## System Workflow

```text
Upload Report
      |
      v
Extract Report Text
      |
      v
Reader Agent
      |
      v
Identify Tests & Values
      |
      v
Risk Flagger + Explainer
      |
      v
Doctor-Prep
      |
      v
Final Analysis
      |
      v
Supabase Storage
      |
      v
Report History & Results
```

---

## Technology Stack

### Frontend

- Streamlit

### Programming

- Python

### Artificial Intelligence

- Groq API
- `openai/gpt-oss-120b`
- Multi-Agent Architecture

### Database & Authentication

- Supabase
- Supabase Authentication
- Supabase Storage

### Document Processing

- PyPDF
- ReportLab

### Data Processing

- Pandas

### Development Tools

- VS Code
- Google Colab
- Git
- GitHub

---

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

---

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/HumaniaWaseem/MedLens-AI.git
```

### 2. Open the Project

```bash
cd MedLens-AI
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Secrets

MedLens AI requires credentials for Groq and Supabase.

For Streamlit Community Cloud, configure the required secrets in the application's settings:

```toml
GROQ_API_KEY = "your_groq_api_key"
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_anon_or_publishable_key"
```

For local development, configure these values through your environment or Streamlit secrets.

**Never upload API keys, passwords, or private credentials to GitHub.**

### 5. Run the Application

```bash
streamlit run app.py
```

The application will start locally and provide a URL for accessing the system.

---

## Supabase Integration

MedLens AI uses Supabase for cloud-based storage and authentication.

The system uses the following main data areas:

- `reports` — report information, uploaded text, ownership, and upload details
- `test_results` — extracted test names, values, units, ranges, and result status
- `explanations` — generated explanations and selected language
- `doctor_prep` — doctor-preparation summaries and questions

Supabase is also used for:

- Authentication
- User-specific data access
- Report storage
- Analysis history

---

## Security

MedLens AI uses several mechanisms to protect user data:

- Supabase Authentication for user sessions
- Row Level Security (RLS) for user-specific records
- Authenticated user IDs for access control
- Private report storage
- Secure handling of application credentials

---

## Project Limitations

MedLens AI has the following limitations:

- It is an informational and educational system, not a diagnostic tool.
- AI-generated explanations may not always be completely accurate.
- Result classification depends on the reference ranges available in the uploaded report.
- Poor-quality or unreadable PDF files may affect text extraction.
- Users should consult qualified healthcare professionals before making medical decisions.

---

## Future Improvements

Planned improvements include:

- Support for additional medical report formats
- Improved extraction accuracy for scanned reports
- More detailed report comparison
- Enhanced multilingual support
- Improved AI response validation
- Additional privacy and security improvements

---

## Live Demo

\<div align="center">

### Try MedLens AI

\<a href="[https://medlens24.streamlit.app/](https://medlens24.streamlit.app/)">
&#x20; \<img src="[https://img.shields.io/badge/Open%20Live%20Application-MedLens%20AI-2ea44f?style=for-the-badge](https://img.shields.io/badge/Open%20Live%20Application-MedLens%20AI-2ea44f?style=for-the-badge)" alt="Open MedLens AI"/>
\</a>

\</div>

---

## Medical Disclaimer

MedLens AI is developed for **educational and informational purposes only**.

It does not provide medical diagnoses, treatment recommendations, or prescriptions. The information generated by the system should not replace professional medical advice.

Always consult a qualified healthcare professional for the interpretation of laboratory results and medical decisions.

---

\<div align="center">

**MedLens AI**

*Making Medical Lab Reports Easier to Understand.*

\</div>

