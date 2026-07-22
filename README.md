# AI Vendor Cybersecurity Risk Automation

An AI-assisted workflow for processing vendor security questionnaires, gathering public evidence, classifying controls, and producing structured assessment reports.

> **Portfolio note:** This repository contains a sanitized portfolio representation of work completed for a UK-based governance, risk, and compliance technology company. Client data, credentials, internal prompts, production infrastructure, and proprietary business logic are not included.

## Problem

Vendor assessments often involve large Excel questionnaires, inconsistent formats, manual evidence collection, and repetitive report preparation. This project was designed to reduce that manual workload while keeping the analyst in control of final decisions.

## Capabilities

- Reads dynamic Excel-based security questionnaires
- Classifies questions into security and compliance domains
- Generates draft responses using LLM-based reasoning
- Collects public evidence links through external search APIs
- Produces structured Excel and HTML outputs
- Supports email-based delivery workflows
- Records application activity for troubleshooting and auditability

## Architecture

```text
Vendor questionnaire
        |
        v
Flask API and parser
        |
        +-------------------+
        |                   |
        v                   v
LLM response engine   Public evidence search
        |                   |
        +---------+---------+
                  |
                  v
       Excel and HTML reports
                  |
                  v
        Review and delivery
```

## Technology stack

- Python
- Flask
- OpenAI-compatible LLM APIs
- Perplexity API
- openpyxl
- HTML templates
- SMTP
- dotenv-based configuration

## Repository structure

```text
.
├── per_aizaz.py
├── randerHTML.py
├── testing_aizaz._email.py
├── api_request.py
├── debug_perplexity_auth.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

```bash
git clone https://github.com/AizazUsman171/AI-Vendor-Cybersecurity-Risk-Automation.git
cd AI-Vendor-Cybersecurity-Risk-Automation
python -m venv venv
```

Activate the environment and install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file from `.env.example`. Never commit real API keys, email passwords, client files, generated reports, or logs containing sensitive information.

## Responsible-use notes

- Generated answers should be reviewed by a qualified security or compliance professional.
- Public evidence may be incomplete, outdated, or ambiguous.
- The system supports assessment workflows; it does not replace formal audits or certification decisions.

## Status

Portfolio and documentation version. Production configuration and confidential client materials are intentionally excluded.
