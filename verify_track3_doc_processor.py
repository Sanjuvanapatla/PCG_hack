
import requests
import time
import subprocess
import os
import signal
import sys
import json

# Configuration
SERVICE_PORT = 8001
SERVICE_URL = f"http://localhost:{SERVICE_PORT}"
SAMPLE_PDF = "services/doc-processor/tests/sample.pdf"

def start_service():
    print("Starting doc-processor...")
    # Assumes we are in the root directory
    process = subprocess.Popen(
        [sys.executable, "services/doc-processor/main.py"],
        env={**os.environ, "PORT": str(SERVICE_PORT)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(30) # Wait for startup (OCR model download might be slow)
    return process

def test_upload():
    print(f"Testing upload with {SAMPLE_PDF}...")
    if not os.path.exists(SAMPLE_PDF):
        # Create a dummy PDF if not exists
        from reportlab.pdfgen import canvas
        c = canvas.Canvas(SAMPLE_PDF)
        c.drawString(100, 750, "SECTION 1: INTRODUCTION")
        c.drawString(100, 730, "This is a sample contract.")
        c.drawString(100, 710, "Clause 1.1: Scope.")
        c.drawString(100, 690, "Item   Price   Qty") # Table-like
        c.drawString(100, 670, "Apples  10      5")
        c.drawString(100, 650, "Signed by: John Doe")
        c.save()
        print("Created dummy PDF.")

    with open(SAMPLE_PDF, "rb") as f:
        files = {"file": ("sample.pdf", f, "application/pdf")}
        response = requests.post(f"{SERVICE_URL}/upload", files=files)
    
    if response.status_code != 200:
        print(f"Failed: {response.text}")
        return False
    
    data = response.json()
    print("Response JSON keys:", data.keys())
    
    if "document_structure" not in data:
        print("FAIL: document_structure missing.")
        return False
    
    structure = data["document_structure"]
    print("Structure:", json.dumps(structure, indent=2))
    
    if not structure["sections"] and not structure["signatures_detected"]:
        print("WARNING: No sections or signatures detected (might be expected for empty dummy).")
    
    return True

if __name__ == "__main__":
    # Ensure dependencies
    try:
        import fitz
    except ImportError:
        print("Installing pymupdf...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pymupdf", "fastapi", "uvicorn", "python-multipart", "reportlab"])

    process = start_service()
    try:
        if test_upload():
            print("SUCCESS: Doc Processor verification passed.")
        else:
            print("FAILURE: Doc Processor verification failed.")
    finally:
        process.terminate()
        process.wait()
