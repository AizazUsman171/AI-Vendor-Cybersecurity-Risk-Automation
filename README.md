# 🔐 Vendor Cybersecurity Due Diligence & Assessment Automation Platform

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Flask Microservices](https://img.shields.io/badge/Flask-Microservices-000000?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![OpenAI GPT-4](https://img.shields.io/badge/OpenAI-GPT--4_Engine-412991?style=flat&logo=openai&logoColor=white)](https://openai.com/)
[![Perplexity AI](https://img.shields.io/badge/Perplexity_AI-Search_&_Evidence-20B2AA?style=flat)](https://www.perplexity.ai/)
[![Excel Automation](https://img.shields.io/badge/openpyxl-Excel_Automation-1D6F42?style=flat&logo=microsoft-excel&logoColor=white)](https://openpyxl.readthedocs.io/)
[![Compliance Frameworks](https://img.shields.io/badge/Compliance-ISO_27001_%7C_SOC_2_%7C_NIST_%7C_TISAX-blue?style=flat)]()

An enterprise AI-driven **Vendor Risk Management (VRM) & Cybersecurity Due Diligence Platform** developed for **C*****x Limited (London)**. 

The platform automates third-party risk assessments for enterprise clients across **Finance, Healthcare, Energy, Government, and Technology**. It ingests Excel vendor questionnaires containing 40 to 800+ complex security controls, performs multi-threaded LLM evaluation, executes live internet evidence search via **Perplexity AI** (retrieving documentation from Microsoft, AWS, and NIST), automatically categorizes security domains, and generates audit-ready HTML & Excel reports with automated email dispatch.

---

## ⚡ The Enterprise Challenge & Solution

| Challenge | Manual Workflow | AI Platform Solution |
| :--- | :--- | :--- |
| **Volume** | 40 to 800+ security questions per vendor | **800+ questions processed automatically in parallel** |
| **Turnaround Time** | 2 to 3 weeks per vendor assessment | **Same-day automated turnaround (< 10x faster)** |
| **Quality & Accuracy** | Analyst fatigue leading to inconsistent answers | **Consistent GPT-4 responses backed by live Perplexity AI evidence** |
| **Compliance Support** | Manual mapping across frameworks | **Auto-aligned to ISO 27001, SOC 2, NIST, TISAX, Essential Eight** |
| **Vendor Onboarding** | Bottlenecks delaying deals | **Automated HTML reports & direct SMTP email delivery** |

---

## 🎯 Key Core Features

- 📥 **Smart Questionnaire Ingestion**: Flexibly ingests dynamic Excel (`.xlsx`) questionnaire formats without rigid column schemas.
- 🤖 **AI-Powered Response Generation**: Utilizes OpenAI GPT models with domain-specific GRC system prompts to generate professional, context-aware compliance answers.
- 🔎 **Perplexity AI Real-Time Evidence Gathering**: Performs live web research via Perplexity API to collect official evidence links from trusted documentation sources (AWS, Azure, Google Cloud, ISO, NIST).
- 🏷️ **Automated Control Domain Classification**: Automatically tags and categorizes security requirements across domains (Access Control, Data Privacy, Cloud Security, Incident Response, Encryption).
- 📊 **Dynamic HTML & Excel Report Generation**: Builds polished HTML reports and updates multi-tab Excel workbooks using `openpyxl`.
- 📧 **Automated Email Delivery System**: Sends completed audit reports directly to vendor representatives and compliance leads.
- 📜 **Audit Compliance Logging**: Detailed request/response logging (`app.log`) for complete auditability.

---

## 🏗️ Platform Architecture

```text
┌────────────────────────────────┐
│  Vendor Questionnaire (Excel)  │ (40 - 800+ Control Questions)
└───────────────┬────────────────┘
                │
                ▼
┌────────────────────────────────┐
│   Flask Microservice Ingestion │
│     & Multi-Thread Parser      │
└───────────────┬────────────────┘
                │
        ┌───────┴────────────────────────────────────────┐
        │                                                │
        ▼                                                ▼
┌───────────────────────────────┐        ┌───────────────────────────────┐
│ OpenAI GPT Engine             │        │ Perplexity AI Search API      │
│ (Domain Classification &      │        │ (Live Evidence Discovery:     │
│ Context-Aware Answers)        │        │  Microsoft, AWS, NIST, ISO)   │
└───────────────┬───────────────┘        └───────────────┬───────────────┘
                │                                        │
                └───────────────────┬────────────────────┘
                                    │
                                    ▼
                        ┌────────────────────────┐
                        │ Excel & HTML Report    │
                        │ Generator (openpyxl)   │
                        └───────────┬────────────┘
                                    │
                                    ▼
                        ┌────────────────────────┐
                        │ Automated SMTP Email   │
                        │ Delivery & Audit Logs  │
                        └────────────────────────┘
```

---

## 📁 Repository Structure

```text
perplexity-data-analysis/
├── per_aizaz.py               # Core processing engine (Perplexity AI + OpenAI pipeline)
├── randerHTML.py              # Dynamic HTML report generator & templating engine
├── testing_aizaz._email.py    # Automated SMTP email delivery module
├── api_request.py             # Flask microservices endpoints & API interface
├── debug_perplexity_auth.py   # Perplexity API authentication & diagnostics
├── requirements.txt           # Python dependencies
├── .env.example               # Template for API keys & SMTP configuration
├── .gitignore                 # Exclusion rules for secrets, logs, and generated files
├── RESTART_INSTRUCTIONS.md    # Service maintenance & restart guide
└── README.md                  # Enterprise platform documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**
- **OpenAI API Key**
- **Perplexity AI API Key** (`PPLX_API_KEY`)

### 2. Installation & Setup

```bash
# 1. Clone the repository
git clone https://github.com/AizazUsman171/Vendor-Cybersecurity-Risk-Automation.git
cd Vendor-Cybersecurity-Risk-Automation

# 2. Create & Activate Virtual Environment
python -m venv venv
# On Windows:
.\venv\Scripts\Activate.ps1
# On Linux/Mac:
source venv/bin/activate

# 3. Install Dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
PPLX_API_KEY=your_perplexity_api_key_here

# Optional evidence search backups
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CSE_ID=your_google_cse_id_here
SERPAPI_KEY=your_serpapi_key_here

# Email Delivery Credentials
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@example.com
SENDER_PASSWORD=your_email_password
```

### 4. Running the Pipeline

```bash
# Run the core questionnaire processor
python per_aizaz.py
```

---

## 📊 Business Impact

- 🚀 **10x Faster Vendor Onboarding**: Reduced assessment turnaround from **2–3 weeks to same-day execution**.
- 🛡️ **Framework Support**: Supports 40+ GRC standards including **ISO 27001, SOC 2, NIST CSF, TISAX, and Essential Eight**.
- 🔍 **Audit Readiness**: 100% verifiable evidence links accompanying every generated control answer.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.