"""
Standalone OCR Engine Testing & Accuracy Evaluation

This script tests OCR algorithms independently:
- PaddleOCR (recommended - fast & accurate)
- EasyOCR (alternative)
- Tesseract (fallback)

Measures accuracy against expected text using:
- Character Error Rate (CER)
- Word Error Rate (WER)
- Confidence scores
"""

import os
import sys
import json
import time
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
import difflib
from collections import defaultdict

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))


@dataclass
class OCRAccuracy:
    """OCR accuracy metrics"""
    engine: str
    file_name: str
    processing_time: float  # seconds
    confidence: float  # overall confidence 0-1
    character_error_rate: float  # CER: lower is better
    word_error_rate: float  # WER: lower is better
    precision: float  # TP/(TP+FP)
    recall: float  # TP/(TP+FN)
    f1_score: float  # Harmonic mean of precision & recall
    extracted_text: str
    expected_text: str = ""
    matches: int = 0
    total_words: int = 0


class OCRTester:
    """Test OCR engines and measure accuracy"""
    
    def __init__(self, use_paddleocr=True, use_easyocr=False, use_tesseract=False):
        self.use_paddleocr = use_paddleocr
        self.use_easyocr = use_easyocr
        self.use_tesseract = use_tesseract
        self.engines = {}
        self._initialize_engines()
        self.results: List[OCRAccuracy] = []
    
    def _initialize_engines(self):
        """Initialize available OCR engines"""
        print("🔧 Initializing OCR Engines...")
        
        if self.use_paddleocr:
            try:
                from paddleocr import PaddleOCR
                self.engines['paddleocr'] = PaddleOCR(use_angle_cls=True, lang='en')
                print("✅ PaddleOCR initialized")
            except ImportError:
                print("⚠️  PaddleOCR not installed. Install with: pip install paddleocr")
        
        if self.use_easyocr:
            try:
                import easyocr
                self.engines['easyocr'] = easyocr.Reader(['en'], gpu=False)
                print("✅ EasyOCR initialized")
            except ImportError:
                print("⚠️  EasyOCR not installed. Install with: pip install easyocr")
        
        if self.use_tesseract:
            try:
                import pytesseract
                from PIL import Image
                self.engines['tesseract'] = pytesseract
                print("✅ Tesseract initialized")
            except ImportError:
                print("⚠️  Tesseract not installed. Install with: pip install pytesseract")
        
        if not self.engines:
            print("❌ No OCR engines available!")
            print("\nInstall at least one:")
            print("  pip install paddleocr")
            print("  pip install easyocr")
            print("  pip install pytesseract")
            sys.exit(1)
    
    def extract_with_paddleocr(self, image_path: str) -> Tuple[str, float]:
        """Extract text using PaddleOCR"""
        if 'paddleocr' not in self.engines:
            raise RuntimeError("PaddleOCR not initialized")
        
        ocr = self.engines['paddleocr']
        result = ocr.ocr(image_path, cls=True)
        
        texts = []
        confidences = []
        
        for line in result:
            for word_info in line:
                text, confidence = word_info
                texts.append(text)
                confidences.append(confidence)
        
        extracted_text = ' '.join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return extracted_text, avg_confidence
    
    def extract_with_easyocr(self, image_path: str) -> Tuple[str, float]:
        """Extract text using EasyOCR"""
        if 'easyocr' not in self.engines:
            raise RuntimeError("EasyOCR not initialized")
        
        reader = self.engines['easyocr']
        result = reader.readtext(image_path, detail=1)
        
        texts = []
        confidences = []
        
        for detection in result:
            text = detection[1]
            confidence = detection[2]
            texts.append(text)
            confidences.append(confidence)
        
        extracted_text = ' '.join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return extracted_text, avg_confidence
    
    def extract_with_tesseract(self, image_path: str) -> Tuple[str, float]:
        """Extract text using Tesseract"""
        if 'tesseract' not in self.engines:
            raise RuntimeError("Tesseract not initialized")
        
        from PIL import Image
        import pytesseract
        
        img = Image.open(image_path)
        extracted_text = pytesseract.image_to_string(img)
        
        # Tesseract confidence is available but needs extra config
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        confidences = [int(conf) for conf in data['confidence'] if int(conf) > 0]
        avg_confidence = sum(confidences) / len(confidences) / 100 if confidences else 0.0
        
        return extracted_text, avg_confidence
    
    def calculate_accuracy(
        self, 
        extracted: str, 
        expected: str
    ) -> Tuple[float, float, float, float, float]:
        """
        Calculate accuracy metrics
        
        Returns: (CER, WER, precision, recall, f1_score)
        """
        # Character Error Rate (CER)
        extracted_chars = set(extracted.lower())
        expected_chars = set(expected.lower())
        
        char_matches = len(extracted_chars & expected_chars)
        char_total = len(expected_chars)
        cer = 1.0 - (char_matches / char_total) if char_total > 0 else 0.0
        
        # Word Error Rate (WER)
        extracted_words = extracted.lower().split()
        expected_words = expected.lower().split()
        
        matcher = difflib.SequenceMatcher(None, extracted_words, expected_words)
        word_matches = sum(1 for _ in matcher.get_matching_blocks() if _.size > 0)
        word_total = len(expected_words)
        wer = 1.0 - (word_matches / word_total) if word_total > 0 else 0.0
        
        # Precision, Recall, F1
        word_matches = len(set(extracted_words) & set(expected_words))
        
        precision = word_matches / len(extracted_words) if extracted_words else 0.0
        recall = word_matches / len(expected_words) if expected_words else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        return cer, wer, precision, recall, f1
    
    async def test_image(
        self, 
        image_path: str, 
        expected_text: str = ""
    ) -> List[OCRAccuracy]:
        """Test all available OCR engines on an image"""
        
        if not os.path.exists(image_path):
            print(f"❌ File not found: {image_path}")
            return []
        
        print(f"\n{'='*70}")
        print(f"📄 Testing: {os.path.basename(image_path)}")
        print(f"{'='*70}")
        
        results = []
        
        # Test PaddleOCR
        if 'paddleocr' in self.engines:
            try:
                print("\n🔄 Running PaddleOCR...")
                start = time.time()
                extracted, confidence = self.extract_with_paddleocr(image_path)
                elapsed = time.time() - start
                
                cer, wer, precision, recall, f1 = self.calculate_accuracy(extracted, expected_text)
                
                result = OCRAccuracy(
                    engine='PaddleOCR',
                    file_name=os.path.basename(image_path),
                    processing_time=elapsed,
                    confidence=confidence,
                    character_error_rate=cer,
                    word_error_rate=wer,
                    precision=precision,
                    recall=recall,
                    f1_score=f1,
                    extracted_text=extracted[:200] + "..." if len(extracted) > 200 else extracted,
                    expected_text=expected_text[:200] + "..." if len(expected_text) > 200 else expected_text,
                    matches=int(precision * 100),
                    total_words=len(extracted.split())
                )
                results.append(result)
                
                print(f"✅ PaddleOCR completed in {elapsed:.2f}s")
                self._print_metrics(result)
                
            except Exception as e:
                print(f"❌ PaddleOCR failed: {e}")
        
        # Test EasyOCR
        if 'easyocr' in self.engines:
            try:
                print("\n🔄 Running EasyOCR...")
                start = time.time()
                extracted, confidence = self.extract_with_easyocr(image_path)
                elapsed = time.time() - start
                
                cer, wer, precision, recall, f1 = self.calculate_accuracy(extracted, expected_text)
                
                result = OCRAccuracy(
                    engine='EasyOCR',
                    file_name=os.path.basename(image_path),
                    processing_time=elapsed,
                    confidence=confidence,
                    character_error_rate=cer,
                    word_error_rate=wer,
                    precision=precision,
                    recall=recall,
                    f1_score=f1,
                    extracted_text=extracted[:200] + "..." if len(extracted) > 200 else extracted,
                    expected_text=expected_text[:200] + "..." if len(expected_text) > 200 else expected_text,
                    matches=int(precision * 100),
                    total_words=len(extracted.split())
                )
                results.append(result)
                
                print(f"✅ EasyOCR completed in {elapsed:.2f}s")
                self._print_metrics(result)
                
            except Exception as e:
                print(f"❌ EasyOCR failed: {e}")
        
        # Test Tesseract
        if 'tesseract' in self.engines:
            try:
                print("\n🔄 Running Tesseract...")
                start = time.time()
                extracted, confidence = self.extract_with_tesseract(image_path)
                elapsed = time.time() - start
                
                cer, wer, precision, recall, f1 = self.calculate_accuracy(extracted, expected_text)
                
                result = OCRAccuracy(
                    engine='Tesseract',
                    file_name=os.path.basename(image_path),
                    processing_time=elapsed,
                    confidence=confidence,
                    character_error_rate=cer,
                    word_error_rate=wer,
                    precision=precision,
                    recall=recall,
                    f1_score=f1,
                    extracted_text=extracted[:200] + "..." if len(extracted) > 200 else extracted,
                    expected_text=expected_text[:200] + "..." if len(expected_text) > 200 else expected_text,
                    matches=int(precision * 100),
                    total_words=len(extracted.split())
                )
                results.append(result)
                
                print(f"✅ Tesseract completed in {elapsed:.2f}s")
                self._print_metrics(result)
                
            except Exception as e:
                print(f"❌ Tesseract failed: {e}")
        
        self.results.extend(results)
        return results
    
    def _print_metrics(self, result: OCRAccuracy):
        """Pretty print accuracy metrics"""
        print(f"   Engine: {result.engine}")
        print(f"   ⏱️  Time: {result.processing_time:.2f}s")
        print(f"   📊 Confidence: {result.confidence:.2%}")
        print(f"   🔤 Character Error Rate: {result.character_error_rate:.2%} (lower is better)")
        print(f"   📝 Word Error Rate: {result.word_error_rate:.2%} (lower is better)")
        print(f"   ✅ Precision: {result.precision:.2%}")
        print(f"   🎯 Recall: {result.recall:.2%}")
        print(f"   📈 F1-Score: {result.f1_score:.2%}")
        print(f"   🔠 Words extracted: {result.total_words}")
    
    def print_summary(self):
        """Print comparison summary"""
        if not self.results:
            print("❌ No results to summarize")
            return
        
        print(f"\n{'='*70}")
        print("📊 OCR ACCURACY COMPARISON SUMMARY")
        print(f"{'='*70}\n")
        
        # Group by file
        by_file = defaultdict(list)
        for result in self.results:
            by_file[result.file_name].append(result)
        
        for file_name, results in by_file.items():
            print(f"\n📄 File: {file_name}")
            print(f"   {'Engine':<15} {'F1-Score':<12} {'CER':<12} {'WER':<12} {'Time(s)':<10}")
            print(f"   {'-'*61}")
            
            # Sort by F1 score descending
            for result in sorted(results, key=lambda r: r.f1_score, reverse=True):
                print(f"   {result.engine:<15} {result.f1_score:>10.2%}  "
                      f"{result.character_error_rate:>10.2%}  "
                      f"{result.word_error_rate:>10.2%}  {result.processing_time:>8.2f}s")
        
        print(f"\n{'='*70}\n")
    
    def save_results(self, output_file: str = "ocr_results.json"):
        """Save results to JSON file"""
        data = [asdict(r) for r in self.results]
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Results saved to {output_file}")


async def main():
    """Run OCR tests"""
    
    # Initialize tester
    tester = OCRTester(
        use_paddleocr=True,
        use_easyocr=False,  # Set to True to test EasyOCR
        use_tesseract=False  # Set to True to test Tesseract
    )
    
    # Example 1: Test with a sample medical document
    print("\n" + "="*70)
    print("🧪 OCR ACCURACY TESTING")
    print("="*70)
    
    # Create sample test image if it exists
    test_images = [
        "e:\\health-chain\\document-verification-service\\storage\\originals\\sample.png",
        "e:\\health-chain\\document-verification-service\\storage\\originals\\medical_doc.png",
    ]
    
    # Expected text for comparison (if you have reference documents)
    expected_text = """
    MEDICAL REPORT
    Date: 2025-10-29
    Patient Name: John Doe
    Patient ID: 123456
    Total Amount: $1,250.00
    
    Diagnosis: General Checkup
    Services Provided: Complete Physical Examination
    Provider: HealthCare Clinic
    """
    
    # Test available images
    found_image = False
    for img_path in test_images:
        if os.path.exists(img_path):
            await tester.test_image(img_path, expected_text)
            found_image = True
            break
    
    if not found_image:
        print("\n⚠️  No test images found in:")
        for img in test_images:
            print(f"   - {img}")
        
        print("\n📝 To test OCR, provide image path:")
        print("   python ocr_tester.py <image_path> [expected_text_file]")
        print("\nOr use with your own document:")
        print("   python ocr_tester.py 'C:\\path\\to\\medical_doc.png'")
    
    # Print summary
    tester.print_summary()
    
    # Save results
    tester.save_results("e:\\health-chain\\ocr_test_results.json")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Command line usage
        image_path = sys.argv[1]
        expected_text = ""
        
        if len(sys.argv) > 2:
            # Load expected text from file
            try:
                with open(sys.argv[2], 'r') as f:
                    expected_text = f.read()
            except:
                print(f"⚠️  Could not read expected text file: {sys.argv[2]}")
        
        tester = OCRTester(use_paddleocr=True, use_easyocr=False, use_tesseract=False)
        
        async def test():
            await tester.test_image(image_path, expected_text)
            tester.print_summary()
            tester.save_results("e:\\health-chain\\ocr_test_results.json")
        
        asyncio.run(test())
    else:
        # Run default test
        asyncio.run(main())