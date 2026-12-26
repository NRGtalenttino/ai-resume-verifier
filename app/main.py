from io import BytesIO

import pymupdf
from fastapi import FastAPI, File, HTTPException, UploadFile

MAX_UPLOAD_SIZE = 5 * 1024 * 1024
PDF_SIGNATURE = b"%PDF-"

app = FastAPI(title="AI Resume Verifier")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy", "application": "AI Resume Verifier"}


@app.post("/resumes/upload")
async def upload_resume(file: UploadFile = File(...)) -> dict[str, str]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported")

    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds the 5 MB limit")
    if not content.startswith(PDF_SIGNATURE):
        raise HTTPException(status_code=415, detail="Uploaded file is not a PDF")

    try:
        with pymupdf.open(stream=BytesIO(content), filetype="pdf") as document:
            if document.page_count == 0:
                raise HTTPException(status_code=400, detail="The PDF contains no pages")
            text = "\n".join(page.get_text() for page in document).strip()
    except pymupdf.FileDataError as exc:
        raise HTTPException(status_code=400, detail="The uploaded PDF is invalid") from exc

    if not text:
        raise HTTPException(status_code=400, detail="The PDF contains no extractable text")

    return {"filename": file.filename, "text": text}