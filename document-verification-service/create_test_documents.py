"""
Create test documents for OCR testing

Generates sample medical documents as images for testing OCR accuracy.
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json


def create_simple_medical_doc():
    """Create a simple medical document image"""
    
    # Create image
    width, height = 1000, 1400
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use better font, fallback to default
    try:
        title_font = ImageFont.truetype("arial.ttf", 36)
        header_font = ImageFont.truetype("arial.ttf", 28)
        body_font = ImageFont.truetype("arial.ttf", 20)
        small_font = ImageFont.truetype("arial.ttf", 16)
    except:
        title_font = ImageFont.load_default()
        header_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Draw content
    y_pos = 40
    margin = 50
    line_height = 50
    
    # Title
    draw.text((margin, y_pos), "MEDICAL REPORT", fill='black', font=title_font)
    y_pos += line_height + 20
    
    # Header line
    draw.line([(margin, y_pos), (width - margin, y_pos)], fill='black', width=2)
    y_pos += 30
    
    # Content
    content = [
        ("Date of Examination:", "October 29, 2025"),
        ("Patient Name:", "John Andrew Doe"),
        ("Patient ID:", "DOC-123456"),
        ("Date of Birth:", "January 15, 1985"),
        ("Age:", "40 years"),
        ("Gender:", "Male"),
        ("", ""),
        ("PHYSICIAN INFORMATION:", ""),
        ("Provider Name:", "HealthCare Clinic"),
        ("Physician:", "Dr. Sarah Johnson, MD"),
        ("License Number:", "MD-456789"),
        ("Contact:", "+1-555-0123"),
        ("", ""),
        ("EXAMINATION DETAILS:", ""),
        ("Type of Examination:", "Complete Physical Checkup"),
        ("Duration:", "45 minutes"),
        ("Vital Signs:", ""),
        ("  Blood Pressure:", "120/80 mmHg"),
        ("  Heart Rate:", "72 bpm"),
        ("  Temperature:", "98.6°F"),
        ("  Respiratory Rate:", "16 breaths/min"),
        ("", ""),
        ("FINDINGS:", ""),
        ("General Health Status:", "Excellent"),
        ("Diagnosis:", "Patient is in good health"),
        ("Recommendations:", "Continue current lifestyle"),
        ("", ""),
        ("SERVICES PROVIDED:", ""),
        ("Blood Work Analysis:", "$200.00"),
        ("Physical Examination:", "$150.00"),
        ("Consultation:", "$300.00"),
        ("Lab Processing:", "$100.00"),
        ("Report Generation:", "$50.00"),
        ("", ""),
        ("TOTAL AMOUNT DUE:", "$800.00"),
        ("Payment Status:", "Pending"),
        ("", ""),
        ("Physician Signature:", "___________________"),
    ]
    
    for label, value in content:
        if label == "":
            y_pos += 15
            continue
        
        if label.isupper() and value == "":
            # Section headers
            draw.text((margin, y_pos), label, fill='black', font=header_font)
            y_pos += line_height
        elif label.startswith("  "):
            # Indented content
            draw.text((margin + 30, y_pos), label + " " + value, fill='black', font=body_font)
            y_pos += line_height - 20
        elif value:
            # Label-value pairs
            draw.text((margin, y_pos), label, fill='black', font=body_font)
            draw.text((margin + 400, y_pos), value, fill='black', font=body_font)
            y_pos += line_height - 20
        else:
            draw.text((margin, y_pos), label, fill='black', font=body_font)
            y_pos += line_height - 20
        
        if y_pos > height - 100:
            break
    
    # Footer
    draw.text((margin, height - 80), 
             "This document is confidential and intended for the patient's medical records only.",
             fill='gray', font=small_font)
    draw.text((margin, height - 50), 
             f"Generated: 2025-10-29 | Document ID: MED-2025-10-29-001",
             fill='gray', font=small_font)
    
    return img


def create_test_documents():
    """Create test documents in storage folder"""
    
    storage_path = Path(__file__).parent / "storage" / "originals"
    storage_path.mkdir(parents=True, exist_ok=True)
    
    print("🖼️  Creating test medical documents...\n")
    
    # Create simple medical document
    print("1️⃣  Creating: medical_report_clean.png")
    img = create_simple_medical_doc()
    doc_path = storage_path / "medical_report_clean.png"
    img.save(doc_path)
    print(f"   ✅ Saved to: {doc_path}")
    print(f"   📊 Size: {img.size[0]}x{img.size[1]} px")
    
    # Create slightly degraded version (for accuracy testing)
    print("\n2️⃣  Creating: medical_report_degraded.png")
    img = create_simple_medical_doc()
    # Reduce quality
    img = img.convert('L').convert('RGB')  # Convert to grayscale and back
    doc_path = storage_path / "medical_report_degraded.png"
    img.save(doc_path, quality=75)
    print(f"   ✅ Saved to: {doc_path}")
    
    # Create document with noise/damage (for difficulty testing)
    print("\n3️⃣  Creating: medical_report_noisy.png")
    img = create_simple_medical_doc()
    import random
    pixels = img.load()
    width, height = img.size
    # Add noise to 5% of pixels
    for _ in range(int(width * height * 0.05)):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        noise_val = random.randint(0, 255)
        pixels[x, y] = (noise_val, noise_val, noise_val)
    doc_path = storage_path / "medical_report_noisy.png"
    img.save(doc_path)
    print(f"   ✅ Saved to: {doc_path}")
    
    # Create expected text file
    print("\n4️⃣  Creating: expected_text.json")
    expected_text = """MEDICAL REPORT
Date of Examination: October 29, 2025
Patient Name: John Andrew Doe
Patient ID: DOC-123456
Date of Birth: January 15, 1985
Age: 40 years
Gender: Male
PHYSICIAN INFORMATION:
Provider Name: HealthCare Clinic
Physician: Dr. Sarah Johnson, MD
License Number: MD-456789
Contact: +1-555-0123
EXAMINATION DETAILS:
Type of Examination: Complete Physical Checkup
Duration: 45 minutes
Vital Signs:
Blood Pressure: 120/80 mmHg
Heart Rate: 72 bpm
Temperature: 98.6°F
Respiratory Rate: 16 breaths/min
FINDINGS:
General Health Status: Excellent
Diagnosis: Patient is in good health
Recommendations: Continue current lifestyle
SERVICES PROVIDED:
Blood Work Analysis: $200.00
Physical Examination: $150.00
Consultation: $300.00
Lab Processing: $100.00
Report Generation: $50.00
TOTAL AMOUNT DUE: $800.00
Payment Status: Pending"""
    
    expected_path = storage_path / "expected_text.json"
    with open(expected_path, 'w') as f:
        json.dump({
            "expected_text": expected_text,
            "document_type": "medical_report",
            "created": "2025-10-29",
            "key_fields": {
                "patient_name": "John Andrew Doe",
                "patient_id": "DOC-123456",
                "provider": "HealthCare Clinic",
                "total_amount": "$800.00",
                "date": "October 29, 2025"
            }
        }, f, indent=2)
    print(f"   ✅ Saved to: {expected_path}")
    
    # Summary
    print("\n" + "="*70)
    print("✅ TEST DOCUMENTS CREATED SUCCESSFULLY")
    print("="*70)
    print(f"\nLocation: {storage_path}")
    print("\nFiles created:")
    print("  1. medical_report_clean.png - Clean, high quality")
    print("  2. medical_report_degraded.png - Lower quality JPEG")
    print("  3. medical_report_noisy.png - With noise/damage")
    print("  4. expected_text.json - Ground truth text")
    print("\n🧪 Now you can test OCR accuracy:")
    print("\n  python ocr_standalone.py storage/originals/medical_report_clean.png paddleocr")
    print("  python ocr_tester.py")
    print("\n" + "="*70)


if __name__ == "__main__":
    create_test_documents()