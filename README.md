# Meeting AI Agent

AI-powered multi-agent meeting intelligence system integrated with HubSpot CRM.

This project uses Python, CrewAI, Groq LLMs and HubSpot APIs to transform meeting transcripts into operational actions automatically.

The system analyzes meetings, extracts insights, identifies risks, generates operational tasks and integrates directly with HubSpot CRM.

---

# Features

- AI meeting analysis
- Multi-agent architecture with CrewAI
- Executive meeting summaries
- Task extraction
- Risk identification
- HubSpot task automation
- Structured outputs with Pydantic
- Modular and scalable architecture
- CRM operational intelligence

---

# Architecture

```text
Meeting Transcript
        ↓
     CrewAI
        ↓
 ┌───────────────┐
 │ Summary Agent │
 └───────────────┘
        ↓
 ┌────────────┐
 │ Task Agent │
 └────────────┘
        ↓
 ┌────────────┐
 │ Risk Agent │
 └────────────┘
        ↓
   HubSpot CRM
```

---

# Tech Stack

- Python 3.11
- CrewAI
- Groq API
- Pydantic
- HubSpot API
- Requests
- Python Dotenv

---

# Project Structure

```text
app/
│
├── __init__.py
│
├── agents/
│   ├── __init__.py
│   └── meeting_agent.py
│
├── crew/
│   ├── __init__.py
│   ├── agents.py
│   ├── tasks.py
│   └── crew.py
│
├── models/
│   ├── __init__.py
│   └── meeting_response.py
│
├── services/
│   ├── __init__.py
│   ├── groq_service.py
│   └── hubspot_service.py
│
├── utils/
│   ├── __init__.py
│   └── logger.py
│
└── main.py
```

---

# AI Agents

## Summary Agent

Responsible for generating executive summaries from meetings.

### Responsibilities

- Summarize meetings
- Highlight important discussions
- Extract business context
- Create executive summaries

---

## Task Agent

Responsible for identifying operational tasks and next steps.

### Responsibilities

- Extract operational actions
- Identify follow-ups
- Generate actionable tasks
- Support RevOps workflows

---

## Risk Agent

Responsible for identifying operational and commercial risks.

### Responsibilities

- Detect bottlenecks
- Identify missing processes
- Analyze operational risks
- Detect commercial concerns

---

# Installation

## Clone Repository

```bash
git clone <repository_url>
cd meeting-ai
```

---

## Create Virtual Environment

```bash
py -3.11 -m venv .venv
```

---

## Activate Virtual Environment

### Windows

```bash
.venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file in the root directory.

```env
GROK_API_KEY=your_groq_api_key
HUBSPOT_ACCESS_TOKEN=your_hubspot_access_token
```

---

# Running the Project

```bash
python -m app.main
```

---

# Example Meeting Input

```text
Client wants to implement HubSpot.

Problems:
- disorganized pipeline
- no SDR process
- lack of automation

Next steps:
- send proposal
- schedule technical meeting

Deadline:
30 days
```

---

# Example Output

```text
SUMMARY:

Implementation of HubSpot for pipeline organization and process automation.

TASKS:

- Analyze current pipeline
- Develop SDR process
- Implement automations

RISKS:

- Disorganized pipeline
- Lack of SDR process
- Lack of automation
```

---

# HubSpot Integration

The system can automatically:

- Create tasks
- Update CRM records
- Generate operational follow-ups
- Support RevOps workflows
- Automate CRM operational processes

---

# Multi-Agent Workflow

```text
Meeting Transcript
        ↓
Summary Agent
        ↓
Task Agent
        ↓
Risk Agent
        ↓
HubSpot CRM
```

---

# Current Capabilities

- Process meeting transcripts
- Generate executive summaries
- Extract operational tasks
- Identify risks and bottlenecks
- Create HubSpot tasks automatically
- Validate outputs with Pydantic
- Coordinate multiple AI agents

---

# Future Improvements

- Audio upload support
- Speech-to-text integration
- Real-time meeting assistant
- Deal intelligence analysis
- Sentiment analysis
- Workflow automation builder
- FastAPI backend
- MongoDB persistence
- Slack integration
- Dashboard UI
- Real-time CRM updates
- AI workflow orchestration

---

# Requirements

- Python 3.11
- HubSpot Private App
- Groq API Key

---

# Author

Luan

AI RevOps & Automation Architecture
