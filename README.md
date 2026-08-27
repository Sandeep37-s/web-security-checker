# Website Security Checker

A beginner-friendly full-stack security assessment tool built with Python + FastAPI and a lightweight HTML/Tailwind frontend. It performs only passive, non-intrusive checks and is intended for sites you own or are authorized to test.

## Features

- URL validation to block SSRF-prone targets such as localhost, private ranges, loopback, and link-local addresses
- HTTPS and HTTP-to-HTTPS redirect checks
- Security header checks for HSTS, CSP, X-Content-Type-Options, Referrer-Policy, and Permissions-Policy
- Server header review
- Cookie security review
- Final HTTP status and response time
- Simple educational score out of 100

## Project Structure

```text
website-security-checker/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── scanner/
│   │   │   ├── cookies.py
│   │   │   ├── headers.py
│   │   │   ├── https.py
│   │   │   └── scoring.py
│   │   └── security/
│   │       └── url_validator.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── styles.css
└── README.md
```

## Run Locally on Windows

1. Open a terminal in the project root.
2. Create a virtual environment:

```powershell
cd "C:\Users\sande\Downloads\web security auto checker\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Start the backend:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. Open the browser to:

```text
http://localhost:8000/
```

## API Endpoints

- `GET /` - serves the frontend dashboard
- `GET /api/health` - health check
- `POST /api/scan` - accepts JSON like `{"url":"https://example.com"}` and returns a structured security report

## Security Notes

This project intentionally performs only passive checks and does not execute downloaded content, attempt exploitation, or scan ports or paths. It is designed as a learning tool and should only be used against systems you own or are authorized to test.
"# web-security-checker" 
