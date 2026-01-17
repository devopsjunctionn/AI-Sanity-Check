# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-17

### Added

#### Core Features
- **Code Parser**: AST-based Python code parser that extracts all function and method calls
- **Verification Engine**: Semantic search against indexed documentation using ChromaDB
- **Documentation Indexer**: Indexes Python stdlib and 50+ popular packages
- **FastAPI Backend**: Production-ready API with `/api/verify` endpoint

#### Security
- Rate limiting (100 requests/minute per IP)
- Security headers (CSP, X-Frame-Options, XSS protection)
- Input validation and sanitization
- Request size limits

#### User Interface
- Modern dark theme with glassmorphism effects
- Color-coded verification results (green/yellow/red)
- Real-time line numbers in code editor
- Filter tabs for results (All/Issues/Verified)
- Toast notifications for feedback
- Keyboard shortcuts (Ctrl+Enter to verify, Tab for indent)
- Responsive design for mobile

#### Indexed Packages
- Python standard library (~7,300 functions)
- AWS SDK (boto3) with 25+ services (~1,500 methods)
- Data science: pandas, numpy, scipy, matplotlib
- Machine learning: sklearn, tensorflow, pytorch
- Web frameworks: flask, django, fastapi
- Databases: sqlalchemy, pymongo, redis
- And 40+ more popular packages

#### DevOps
- Dockerfile for containerization
- docker-compose.yml for easy deployment
- Environment-based configuration
- Structured logging

### Technical Details
- ChromaDB for vector storage with sentence-transformers embeddings
- FastAPI with async support
- Pydantic for data validation
- Comprehensive test suite

---

## Future Roadmap

### [1.1.0] - Planned
- [ ] VS Code extension
- [ ] CLI tool for terminal usage
- [ ] GitHub Action for CI/CD integration
- [ ] More language support (JavaScript, TypeScript)

### [1.2.0] - Planned
- [ ] Real-time verification as you type
- [ ] Custom documentation sources
- [ ] Team/organization features
- [ ] Usage analytics dashboard

### [2.0.0] - Planned
- [ ] Multi-language support
- [ ] IDE plugins (JetBrains, Sublime)
- [ ] Self-hosted enterprise version
- [ ] API key authentication
