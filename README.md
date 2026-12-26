# AI Resume Verifier

A Python and FastAPI foundation for the AI Resume Analysis and Job Matching
Platform. It provides a health endpoint and secure, in-memory PDF resume text
extraction.

## Requirements

- Python 3.10 or newer
- pip

## Set up locally

From the project root, create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the application

```powershell
python -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API
documentation is available at `http://127.0.0.1:8000/docs`.

Check the health endpoint:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

It returns:

```json
{
  "status": "healthy",
  "application": "AI Resume Verifier"
}
```

## Upload a resume

Start the application, then open `http://127.0.0.1:8000/docs` in your browser.
Expand **POST /resumes/upload**, select **Try it out**, choose a PDF file in the
`file` field, and select **Execute**. The endpoint accepts PDFs up to 5 MB and
returns the filename and extracted text as JSON. Uploaded files are processed
in memory and are not permanently stored.

## Run tests

```powershell
python -m pytest
```