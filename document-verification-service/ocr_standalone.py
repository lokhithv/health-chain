"""
Standalone OCR Module - No FastAPI dependency

Simple, direct OCR testing without the full app context.
Supports: PaddleOCR, EasyOCR, Tesseract
"""

import os
import sys
from typing import Tuple, List, Dict, Any
from dataclasses import dataclass
import time

# Fix Windows encoding issues (CP1252 vs UTF-8)
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


@dataclass
class OCRResult:
    """OCR extraction result"""
    text: str
    confidence: float
    processing_time: float
    engine: str
    words: List[Dict[str, Any]]  # List of {text, confidence, bbox}


class SimpleOCR:
    """Lightweight OCR wrapper supporting multiple engines"""
    
    def __init__(self, engine: str = "paddleocr"):
        """
        Initialize OCR engine
        
        Args:
            engine: One of 'paddleocr', 'easyocr', 'tesseract'
        """
        self.engine_name = engine.lower()
        self.engine = None
        self._initialize()
    
    def _initialize(self):
        """Initialize the selected OCR engine"""
        if self.engine_name == "paddleocr":
            self._init_paddleocr()
        elif self.engine_name == "easyocr":
            self._init_easyocr()
        elif self.engine_name == "tesseract":
            self._init_tesseract()
        else:
            raise ValueError(f"Unknown engine: {self.engine_name}")
    
    def _init_paddleocr(self):
        """Initialize PaddleOCR"""
        try:
            from paddleocr import PaddleOCR
            print("🔧 Initializing PaddleOCR...")
            # Use new parameter name (use_angle_cls is deprecated in 3.3+)
            try:
                self.engine = PaddleOCR(use_textline_orientation=True, lang='en')
            except TypeError:
                # Fallback for older versions
                print("⚠️  Trying with deprecated use_angle_cls parameter...")
                self.engine = PaddleOCR(use_angle_cls=True, lang='en')
            print("✅ PaddleOCR ready")
        except ImportError as ie:
            raise ImportError(
                "PaddleOCR not installed. Install with:\n"
                "  pip install paddleocr"
            ) from ie
        except Exception as e:
            import traceback
            raise RuntimeError(
                f"Failed to initialize PaddleOCR: {str(e)}\n"
                f"Error type: {type(e).__name__}\n"
                f"Traceback: {traceback.format_exc()}\n"
                f"This may be a version compatibility issue. Try:\n"
                f"  pip install --upgrade paddleocr"
            ) from e
    
    def _init_easyocr(self):
        """Initialize EasyOCR"""
        try:
            import easyocr
            print("🔧 Initializing EasyOCR...")
            self.engine = easyocr.Reader(['en'], gpu=False)
            print("✅ EasyOCR ready")
        except ImportError:
            raise ImportError(
                "EasyOCR not installed. Install with:\n"
                "  pip install easyocr"
            )
    
    def _init_tesseract(self):
        """Initialize Tesseract"""
        try:
            import pytesseract
            from PIL import Image
            print("🔧 Initializing Tesseract...")
            print("✅ Tesseract ready")
        except ImportError:
            raise ImportError(
                "Tesseract not installed. Install with:\n"
                "  pip install pytesseract\n"
                "Also install Tesseract binary from: https://github.com/UB-Mannheim/tesseract/wiki"
            )
    
    def extract_text(self, image_path: str) -> OCRResult:
        """Extract text from image"""
        
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        start_time = time.time()
        
        if self.engine_name == "paddleocr":
            result = self._extract_paddleocr(image_path)
        elif self.engine_name == "easyocr":
            result = self._extract_easyocr(image_path)
        elif self.engine_name == "tesseract":
            result = self._extract_tesseract(image_path)
        
        result.processing_time = time.time() - start_time
        return result
    
    def _extract_paddleocr(self, image_path: str) -> OCRResult:
        """Extract using PaddleOCR"""
        ocr = self.engine
        
        # PaddleOCR 3.3+ uses predict() without extra parameters
        try:
            result = ocr.predict(image_path)
        except (TypeError, AttributeError):
            try:
                # Fallback: try old ocr() method without parameters
                result = ocr.ocr(image_path)
            except Exception:
                # If both fail, try predict with minimal signature
                result = ocr.predict([image_path])
        
        words = []
        texts = []
        confidences = []
        
        # Handle various output formats from PaddleOCR versions
        if isinstance(result, list) and len(result) > 0:
            first_item = result[0]
            
            # Format 1: PaddleX OCRResult (3.3+) - dict-like with rec_texts, rec_scores, dt_polys
            if hasattr(first_item, 'keys') and ('rec_texts' in first_item or 'texts' in first_item):
                # This is the new PaddleX format
                ocr_result = first_item
                
                # Get the lists from the result
                rec_texts = ocr_result.get('rec_texts', ocr_result.get('texts', []))
                rec_scores = ocr_result.get('rec_scores', ocr_result.get('confidences', []))
                dt_polys = ocr_result.get('dt_polys', ocr_result.get('boxes', []))
                
                # Iterate through extracted texts with corresponding scores and boxes
                for i, text in enumerate(rec_texts):
                    if text:  # Skip empty texts
                        conf = rec_scores[i] if i < len(rec_scores) else 0.0
                        bbox = dt_polys[i] if i < len(dt_polys) else []
                        
                        texts.append(text)
                        confidences.append(float(conf))
                        words.append({
                            "text": text,
                            "confidence": float(conf),
                            "bbox": bbox.tolist() if hasattr(bbox, 'tolist') else bbox
                        })
            
            # Format 2: list of lists (old API - nested lists)
            elif isinstance(first_item, (list, tuple)):
                for item in result:
                    if isinstance(item, (list, tuple)):
                        for word_info in item:
                            try:
                                points, (text, conf) = word_info[0:2], word_info[1:]
                                texts.append(text)
                                confidences.append(conf)
                                words.append({
                                    "text": text,
                                    "confidence": conf,
                                    "bbox": points
                                })
                            except (ValueError, TypeError, IndexError):
                                pass
            
            # Format 3: list of dicts (alternative format)
            elif isinstance(first_item, dict):
                for item in result:
                    text = item.get('text', '')
                    conf = item.get('confidence', 0.0)
                    bbox = item.get('box', [])
                    if text:
                        texts.append(text)
                        confidences.append(conf)
                        words.append({
                            "text": text,
                            "confidence": conf,
                            "bbox": bbox
                        })
        
        full_text = ' '.join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return OCRResult(
            text=full_text,
            confidence=avg_confidence,
            processing_time=0,
            engine="PaddleOCR",
            words=words
        )
    
    def _extract_easyocr(self, image_path: str) -> OCRResult:
        """Extract using EasyOCR"""
        reader = self.engine
        result = reader.readtext(image_path, detail=1)
        
        words = []
        texts = []
        confidences = []
        
        for detection in result:
            text = detection[1]
            conf = detection[2]
            texts.append(text)
            confidences.append(conf)
            words.append({
                "text": text,
                "confidence": conf,
                "bbox": detection[0]
            })
        
        full_text = ' '.join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return OCRResult(
            text=full_text,
            confidence=avg_confidence,
            processing_time=0,
            engine="EasyOCR",
            words=words
        )
    
    def _extract_tesseract(self, image_path: str) -> OCRResult:
        """Extract using Tesseract"""
        import pytesseract
        from PIL import Image
        
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        
        # Get detailed data
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        words = []
        confidences = []
        
        for i, (word, conf) in enumerate(zip(data['text'], data['confidence'])):
            if word.strip():
                conf_val = int(conf) / 100.0
                confidences.append(conf_val)
                words.append({
                    "text": word,
                    "confidence": conf_val,
                    "bbox": [
                        data['left'][i],
                        data['top'][i],
                        data['width'][i],
                        data['height'][i]
                    ]
                })
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return OCRResult(
            text=text.strip(),
            confidence=avg_confidence,
            processing_time=0,
            engine="Tesseract",
            words=words
        )


def benchmark_ocr(image_path: str, engines: List[str] = None):
    """Benchmark OCR engines on an image"""
    
    if engines is None:
        engines = ["paddleocr"]
    
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"\n{'='*70}")
    print(f"📊 OCR BENCHMARK: {os.path.basename(image_path)}")
    print(f"{'='*70}\n")
    
    results = {}
    
    for engine_name in engines:
        try:
            print(f"🔄 Testing {engine_name}...", end=" ", flush=True)
            ocr = SimpleOCR(engine=engine_name)
            result = ocr.extract_text(image_path)
            results[engine_name] = result
            print(f"✅ ({result.processing_time:.2f}s)")
            print(f"   Confidence: {result.confidence:.2%}")
            print(f"   Words extracted: {len(result.words)}")
            print(f"   Text preview: {result.text[:100]}...")
            print()
        except Exception as e:
            print(f"❌ Error: {e}\n")
    
    # Comparison table
    if results:
        print(f"{'='*70}")
        print("📈 COMPARISON")
        print(f"{'Engine':<15} {'Time(s)':<10} {'Confidence':<15} {'Words':<10}")
        print(f"{'-'*50}")
        for engine, result in results.items():
            print(f"{engine:<15} {result.processing_time:<10.2f} "
                  f"{result.confidence:<14.2%} {len(result.words):<10}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python ocr_standalone.py <image_path> [engine]")
        print("\nSupported engines: paddleocr, easyocr, tesseract")
        print("\nExamples:")
        print("  python ocr_standalone.py image.png paddleocr")
        print("  python ocr_standalone.py document.png easyocr")
        sys.exit(1)
    
    image_path = sys.argv[1]
    engine = sys.argv[2] if len(sys.argv) > 2 else "paddleocr"
    
    try:
        ocr = SimpleOCR(engine=engine)
        result = ocr.extract_text(image_path)
        
        print(f"\n{'='*70}")
        print(f"✅ OCR EXTRACTION RESULT")
        print(f"{'='*70}")
        print(f"Engine: {result.engine}")
        print(f"Processing Time: {result.processing_time:.2f}s")
        print(f"Average Confidence: {result.confidence:.2%}")
        print(f"Words Extracted: {len(result.words)}")
        print(f"\nExtracted Text:")
        print(f"{'-'*70}")
        print(result.text)
        print(f"{'-'*70}\n")
        
        print(f"Detailed Words (top 10):")
        for i, word in enumerate(result.words[:10]):
            print(f"  {i+1}. '{word['text']}' - Confidence: {word['confidence']:.2%}")
        
    except Exception as e:
        import traceback
        print(f"❌ Error: {e}")
        print(f"\nFull traceback:")
        traceback.print_exc()
        sys.exit(1)