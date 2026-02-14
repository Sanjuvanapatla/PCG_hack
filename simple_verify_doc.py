
import requests
import json
import os

SERVICE_URL = "http://localhost:8001"
SAMPLE_PDF = "services/doc-processor/tests/sample.pdf"

def create_dummy_pdf():
    if not os.path.exists("services/doc-processor/tests"):
        os.makedirs("services/doc-processor/tests")
    
    # Minimal PDF header/footer (not valid PDF but might pass if only text extraction relies on loose parsing? No, pymupdf needs valid PDF)
    # Let's rely on the previous script's creation or existing file.
    # If not exists, create a simple text file renamed to .pdf to trigger error or try to use reportlab if installed.
    if not os.path.exists(SAMPLE_PDF):
        try:
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(SAMPLE_PDF)
            c.drawString(100, 750, "SECTION 1: INTRODUCTION")
            c.drawString(100, 730, "Signed by: John Doe")
            c.save()
        except ImportError:
            print("Reportlab not installed, skipping PDF creation. Expecting file to exist.")

def test_upload():
    print(f"Testing upload to {SERVICE_URL}...")
    
    if not os.path.exists(SAMPLE_PDF):
        create_dummy_pdf()
    
    if not os.path.exists(SAMPLE_PDF):
        print(f"Sample PDF {SAMPLE_PDF} not found.")
        return False

    with open(SAMPLE_PDF, "rb") as f:
        files = {"file": ("sample.pdf", f, "application/pdf")}
        try:
            response = requests.post(f"{SERVICE_URL}/upload", files=files, timeout=10)
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    if response.status_code != 200:
        print(f"Failed: {response.text}")
        return False
    
    data = response.json()
    print("Response JSON keys:", data.keys())
    
    if "document_structure" in data:
        print("Structure found:", json.dumps(data["document_structure"], indent=2))
        return True
    else:
        print("Structure MISSING.")
        return False

if __name__ == "__main__":
    if test_upload():
        print("SUCCESS")
    else:
        print("FAILURE")
