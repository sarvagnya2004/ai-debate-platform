---
title: AI Debate Platform
emoji: 🎭
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: "4.16.0"
app_file: app.py
pinned: false
---

# AI Debate Platform - FastAPI + Gradio

A multi-agent AI debate system with separated backend and frontend architecture. Deploy on Hugging Face Spaces or run locally.

## Architecture

```
Frontend (Gradio UI - Port 7860)
         ↓
    REST API
         ↓
Backend (FastAPI - Port 8000)
         ↓
    Groq API (Llama 3.3 70B)
```

## Features

- **Dual AI Agents** - Independent reasoning and argumentation
- **Multi-Round Debates** - 1-5 rounds of structured debate
- **AI-Powered Analysis** - Automated summary and winner declaration
- **Microservices** - Separated frontend and backend (local) or unified (HF Spaces)

## Hugging Face Deployment

1. **Create a new Space** at [huggingface.co/spaces](https://huggingface.co/spaces)
2. Choose **Gradio** as SDK
3. Clone and push this repo, or use the HF CLI:
   ```bash
   huggingface-cli login
   git clone https://huggingface.co/spaces/YOUR_USERNAME/ai-debate-platform
   cd ai-debate-platform
   # Copy your project files here, then:
   git add . && git commit -m "Add AI Debate app" && git push
   ```
4. **Add Secret**: In Space Settings → Variables, add `GROQ_API_KEY` (get free key from [console.groq.com](https://console.groq.com))

## GitHub Setup

```bash
# Initialize (if not already)
git init
git add .
git commit -m "Initial commit: AI Debate Platform"

# Create repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/ai_debate_fastapi.git
git branch -M main
git push -u origin main
```

## Local Development

### Prerequisites
- Python 3.8+
- Groq API Key (free from [console.groq.com](https://console.groq.com))

### Installation

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:
```
GROQ_API_KEY=your_api_key_here
```

### Run Locally

**Terminal 1 - Backend:**
```bash
cd ai_debate_withFAstAPI
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
python -m frontend.gradio_app
```

- Frontend: http://localhost:7860
- API Docs: http://localhost:8000/docs

## Project Structure

```
ai_debate_withFAstAPI/
├── app.py              # HF Spaces entry (standalone)
├── backend/
│   ├── main.py         # FastAPI app
│   ├── models.py       # Pydantic models
│   └── services/
│       └── llm_service.py
├── frontend/
│   └── gradio_app.py   # Local Gradio (calls API)
├── requirements.txt
└── README.md
```

## API Endpoints

- `GET /health` - Health check
- `POST /api/debate/start` - Start debate
- `POST /api/debate/summary` - Generate summary

## License

MIT License
