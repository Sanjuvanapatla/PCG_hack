from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image, ImageDraw, ImageFont
import os

# Create Clean PDF (Digital Text)
def create_clean_pdf(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    c.drawString(100, 750, "Test Document - Clean PDF")
    c.drawString(100, 730, "Section 1: Introduction")
    c.drawString(100, 710, "This is a clean, digitally created PDF with selectable text.")
    c.drawString(100, 690, "The confidence score for parsing this should be 1.0.")
    c.drawString(100, 670, "Clause 1.1: This is a specific clause for testing chunking.")
    c.save()
    print(f"Created {filename}")

# Create Scanned/Image PDF (OCR Required)
def create_scanned_pdf(filename):
    # Create an image with text
    img = Image.new('RGB', (612, 792), color='white')
    d = ImageDraw.Draw(img)
    try:
        # Use default font, might not look great but works
        font = ImageFont.load_default() 
        # Or try to load a ttf if available, but default is safer
    except:
        font = None
        
    d.text((50, 50), "Test Document - Scanned PDF", fill=(0, 0, 0))
    d.text((50, 100), "Section 2: Scanned Content", fill=(0, 0, 0))
    d.text((50, 150), "This page is an image. It requires OCR to extract text.", fill=(0, 0, 0))
    d.text((50, 200), "Clause 2.1: OCR confidence should be less than 1.0 but high.", fill=(0, 0, 0))
    
    # Save image temporarily
    img_path = "temp_scanned.png"
    img.save(img_path)
    
    # Create PDF with image
    c = canvas.Canvas(filename, pagesize=letter)
    c.drawImage(img_path, 0, 0, width=612, height=792)
    c.save()
    
    os.remove(img_path)
    print(f"Created {filename}")

# Create Mixed PDF (Page 1 Clean, Page 2 Scanned)
def create_mixed_pdf(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    
    # Page 1: Clean Text
    c.drawString(100, 750, "Test Document - Mixed PDF (Page 1)")
    c.drawString(100, 730, "Section 3: Hybrid Document")
    c.drawString(100, 710, "This first page is digital text.")
    c.showPage()
    
    # Page 2: Scanned Image
    img = Image.new('RGB', (612, 792), color='white')
    d = ImageDraw.Draw(img)
    d.text((50, 50), "Test Document - Mixed PDF (Page 2)", fill=(0, 0, 0))
    d.text((50, 100), "This second page is an image.", fill=(0, 0, 0))
    
    img_path = "temp_mixed.png"
    img.save(img_path)
    
    c.drawImage(img_path, 0, 0, width=612, height=792)
    c.save()
    
    os.remove(img_path)
    print(f"Created {filename}")

if __name__ == "__main__":
    create_clean_pdf("test_clean.pdf")
    create_scanned_pdf("test_scanned.pdf")
    create_mixed_pdf("test_mixed.pdf")
