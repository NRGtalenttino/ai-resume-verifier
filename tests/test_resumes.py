from io import BytesIO

import pymupdf
from fastapi.testclient import TestClient

from app.main import MAX_UPLOAD_SIZE, app

client = TestClient(app)


def create_pdf(text: str = "Jane Doe - Software Engineer") -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    content = document.tobytes()
    document.close()
    return content


def test_upload_extracts_text_from_pdf() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("resume.pdf", create_pdf(), "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json() == {
        "filename": "resume.pdf",
        "text": "Jane Doe - Software Engineer",
    }


def test_upload_rejects_non_pdf_file() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("resume.pdf", b"not a PDF", "application/pdf")},
    )

    assert response.status_code == 415


def test_upload_rejects_non_pdf_content_type() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("resume.pdf", create_pdf(), "application/octet-stream")},
    )

    assert response.status_code == 415


def test_upload_rejects_malformed_pdf() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("resume.pdf", b"%PDF-1.7\nmalformed", "application/pdf")},
    )

    assert response.status_code == 400


def test_upload_rejects_empty_file() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )

    assert response.status_code == 400


def test_upload_rejects_pdf_without_extractable_text() -> None:
    response = client.post(
        "/resumes/upload",
        files={"file": ("empty.pdf", create_pdf(""), "application/pdf")},
    )

    assert response.status_code == 400


def test_upload_rejects_oversized_file() -> None:
    oversized_pdf = b"%PDF-" + b"0" * MAX_UPLOAD_SIZE
    response = client.post(
        "/resumes/upload",
        files={"file": ("large.pdf", BytesIO(oversized_pdf), "application/pdf")},
    )

    assert response.status_code == 413
