# 🤖 AI Code Review Bot

An **agentic AI-powered code reviewer** built with **FastAPI + LangChain**. Paste code or give it a GitHub URL and it returns a structured review — bugs, security issues, performance problems, and a quality score.

> **Resume-worthy project** — demonstrates: FastAPI, LangChain, async Python, Pydantic, GitHub API integration, structured LLM output.

---

## 🎯 Features

- 📋 **Paste code** or provide a **GitHub file URL**
- 🐛 **Bug detection** — logic errors, edge cases, exception handling
- 🔐 **Security analysis** — injection risks, exposed secrets, unsafe patterns
- ⚡ **Performance review** — inefficient loops, N+1, memory issues
- 🏆 **Quality score** — 0–10 with detailed reasoning
- 💡 **Refactored snippet** — improved version of the worst section
- 📊 **Severity filtering** — critical / high / medium / low
- 🕓 **Review history** — all past reviews stored in-session

---

## 🏗️ Architecture

```
User (code / GitHub URL)
        ↓
FastAPI async endpoint
        ↓
GitHub fetcher (httpx) — if URL provided
        ↓
LangChain prompt chain → GPT-4o-mini / Gemini
        ↓
Pydantic parses structured JSON response
        ↓
ReviewResponse: score + issues + positives + refactor
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/yourusername/ai-code-review-bot
cd ai-code-review-bot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Add your OPENAI_API_KEY in .env

uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for API docs.
Open **frontend/index.html** in browser for the UI.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/review` | Review code or GitHub URL |
| `GET` | `/api/v1/reviews` | List recent reviews |
| `GET` | `/api/v1/reviews/{id}` | Get specific review |
| `GET` | `/health` | Health check |

---

## 💡 Example Request

```bash
# Review a GitHub file
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/user/repo/blob/main/app.py",
    "focus": "security"
  }'

# Review raw code
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def divide(a, b):\n    return a / b",
    "language": "Python"
  }'
```

## Example Response

```json
{
  "review_id": "a1b2c3d4",
  "filename": "app.py",
  "lines_analyzed": 120,
  "result": {
    "overall_score": 6.5,
    "language": "Python",
    "summary": "The code has a solid structure but contains a critical division by zero vulnerability and lacks input validation throughout.",
    "issues": [
      {
        "line_number": 12,
        "category": "bug",
        "severity": "critical",
        "title": "Division by zero not handled",
        "description": "The divide() function will raise ZeroDivisionError if b=0",
        "suggestion": "Add a check: if b == 0: raise ValueError('Cannot divide by zero')",
        "code_snippet": "def divide(a, b):\n    return a / b"
      }
    ],
    "positive_aspects": ["Clear function naming", "Good use of type hints"],
    "refactored_snippet": "def divide(a: float, b: float) -> float:\n    if b == 0:\n        raise ValueError('Cannot divide by zero')\n    return a / b"
  }
}
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| **FastAPI** | Async REST API |
| **LangChain** | LLM prompt chaining |
| **GPT-4o-mini** | Code analysis LLM |
| **Pydantic** | Response validation & schema |
| **httpx** | Async GitHub file fetching |
| **uvicorn** | ASGI server |

---

## 📁 Project Structure

```
code-review-bot/
├── app/
│   ├── main.py                  ← FastAPI entry point
│   ├── core/config.py           ← Settings
│   ├── models/schemas.py        ← Pydantic models
│   ├── api/
│   │   ├── review.py            ← Review endpoints
│   │   └── health.py            ← Health check
│   └── services/
│       ├── review_service.py    ← LangChain agent
│       └── github_service.py    ← GitHub URL fetcher
├── frontend/index.html          ← Dashboard UI
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔮 Future Improvements

- [ ] PostgreSQL for persistent review history
- [ ] Webhook support — auto-review on GitHub PR
- [ ] Multi-file / full repo review
- [ ] Language-specific rules (ESLint, PEP8, etc.)
- [ ] Diff-based review (only review changed lines)
- [ ] JWT auth for team usage
