# AI Sanity Check 🔍

> **Detect AI hallucinations in your Python code before they waste your time.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-00a393.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Problem

AI coding assistants like GitHub Copilot and ChatGPT often **hallucinate**—inventing functions and methods that sound plausible but don't actually exist. This leads developers on frustrating multi-hour debugging sessions trying to fix code that was never correct.

**Example:** An AI might suggest `s3.createTemporaryLink()` which looks perfectly reasonable, but AWS's actual method is `generate_presigned_url()`. Without knowing this, you waste hours debugging the "wrong" code.

## Solution

AI Sanity Check instantly verifies every function call in your code against our indexed database of **11,500+ official Python functions** from:

- 🐍 Python standard library
- ☁️ AWS SDK (boto3) - 25+ services
- 📊 Data science (pandas, numpy, scipy)
- 🔥 Machine learning (sklearn, tensorflow, pytorch)
- 🌐 Web frameworks (flask, django, fastapi)
- 🗄️ Databases (sqlalchemy, pymongo, redis)
- And 50+ more popular packages

## Features

- ✅ **Instant Verification** - Results in under 1 second
- 🚦 **Color-Coded Results** - Green (verified), Yellow (caution), Red (hallucination)
- 🔒 **Privacy-First** - All analysis happens locally, no code is stored
- 📱 **Modern UI** - Dark theme with smooth animations
- ⌨️ **Keyboard Shortcuts** - Ctrl+Enter to verify instantly
- 🔌 **API Access** - Integrate into your CI/CD pipeline

---

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/your-username/ai-sanity-check.git
cd ai-sanity-check

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Build the Index

```bash
python scripts/index_docs.py
```

This indexes 11,500+ functions from Python stdlib and popular packages. Takes ~2 minutes on first run.

### 3. Run the Server

```bash
cd backend
uvicorn app.main:app --reload
```

### 4. Open in Browser

Visit **http://localhost:8000** and start verifying code!

---

## Usage

### Web Interface

1. Paste your AI-generated Python code
2. Click **Verify Code** (or press `Ctrl+Enter`)
3. Review color-coded results

### API

```bash
curl -X POST http://localhost:8000/api/verify \
  -H "Content-Type: application/json" \
  -d '{"code": "import boto3\ns3 = boto3.client(\"s3\")\ns3.createTemporaryLink()"}'
```

Response:
```json
{
  "results": [
    {
      "function_call": "s3.createTemporaryLink",
      "status": "hallucination",
      "color": "red",
      "message": "✗ Not found in official documentation. Likely AI hallucination.",
      "suggestions": ["generate_presigned_url", "get_object"]
    }
  ],
  "summary": {
    "hallucination": 1,
    "verified": 1,
    "message": "⚠ Found 1 potential hallucination(s)!"
  }
}
```

---

## Docker

```bash
# Build and run
docker-compose up --build

# Or use Docker directly
docker build -t ai-sanity-check .
docker run -p 8000:8000 ai-sanity-check
```

---

## Configuration

Copy `.env.example` to `.env` and customize:

```bash
# Server
PORT=8000
DEBUG=false

# Security
RATE_LIMIT_REQUESTS=100
MAX_CODE_LENGTH=50000

# Logging
LOG_LEVEL=INFO
```

---

## Project Structure

```
ai-sanity-check/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── api/verify.py        # Verification endpoint
│   │   └── core/
│   │       ├── parser.py        # AST code parser
│   │       ├── verifier.py      # Verification logic
│   │       ├── embeddings.py    # ChromaDB manager
│   │       ├── security.py      # Rate limiting, headers
│   │       └── config.py        # Environment config
│   └── data/                    # ChromaDB storage
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── tests/
├── scripts/
│   └── index_docs.py            # Build documentation index
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Indexed Packages

| Category | Packages |
|----------|----------|
| **AWS** | boto3, botocore (25+ services) |
| **HTTP** | requests, httpx, aiohttp, urllib3 |
| **Web** | flask, django, fastapi, starlette |
| **Data** | pandas, numpy, scipy, matplotlib |
| **ML** | sklearn, tensorflow, torch, transformers |
| **Database** | sqlalchemy, pymongo, redis, psycopg2 |
| **Testing** | pytest, unittest, mock |
| **DevOps** | docker, kubernetes, paramiko |
| **Security** | cryptography, jwt, passlib |
| **Utils** | click, pydantic, tqdm, rich |

---

## Security

- **Rate Limiting**: 100 requests/minute per IP
- **Input Validation**: Max 50KB code, sanitized inputs
- **Security Headers**: CSP, X-Frame-Options, XSS protection
- **No Data Storage**: Code is analyzed and discarded

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

MIT License - see [LICENSE](LICENSE) for details.

---

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Vector search powered by [ChromaDB](https://www.trychroma.com/)
- Embeddings by [Sentence Transformers](https://www.sbert.net/)

---

**Stop wasting hours on AI-invented functions. Verify your code in seconds.** 🔍
