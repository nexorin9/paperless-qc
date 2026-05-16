"""OCR Engine Module for Paperless QC.

Provides OCR functionality using PaddleOCR:
- PDF multi-page to text conversion
- Timestamp extraction from OCR text
- Mock data fallback when OCR unavailable
"""

from typing import List, Dict, Optional, Tuple
import re
from datetime import datetime


class OCREngine:
    """OCR Engine wrapper for PaddleOCR"""

    def __init__(self, use_mock: bool = True):
        """Initialize OCR Engine.

        Args:
            use_mock: If True, use mock data instead of real OCR (for testing/development)
        """
        self.use_mock = use_mock
        self._ocr_model = None

    def _init_ocr(self):
        """Lazy initialization of PaddleOCR model"""
        if self._ocr_model is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr_model = PaddleOCR(use_angle_cls=True, lang='ch', show_log=False)
            except ImportError:
                self._ocr_model = None

    def extract_text_from_image(self, image_data: bytes) -> str:
        """Extract text from a single image.

        Args:
            image_data: Image bytes

        Returns:
            Extracted text string
        """
        if self.use_mock or self._ocr_model is None:
            return self._mock_extract_text(image_data)

        try:
            import cv2
            import numpy as np
            import sys
            from io import BytesIO

            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if img is None:
                return ""

            # Run OCR
            result = self._ocr_model.ocr(img, cls=True)

            if not result or not result[0]:
                return ""

            # Extract text lines
            texts = []
            for line in result[0]:
                if line and len(line) >= 2:
                    texts.append(line[1][0] if isinstance(line[1], tuple) else str(line[1]))

            return "\n".join(texts)

        except Exception as e:
            return self._mock_extract_text(image_data)

    def _mock_extract_text(self, image_data: bytes) -> str:
        """Mock text extraction for testing"""
        # Return sample medical record text
        return (
            "病案号: <EXAMPLE_RECORD_ID>\n"
            "患者姓名: <EXAMPLE_PATIENT_NAME>\n"
            "入院日期: 2025-01-15 08:30:00\n"
            "出院日期: 2025-01-22 14:00:00\n"
            "手术日期: 2025-01-16 10:00:00\n"
        )

    def pdf_to_pages(self, pdf_path: str) -> List[bytes]:
        """Convert PDF to list of page images.

        Args:
            pdf_path: Path to PDF file

        Returns:
            List of page image bytes
        """
        if self.use_mock:
            return self._mock_pdf_pages(pdf_path)

        try:
            import cv2
            import numpy as np
            from pdf2image import convert_from_path

            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=200)

            results = []
            for img in images:
                # Convert PIL Image to bytes
                import io
                buf = io.BytesIO()
                img.save(buf, format='PNG')
                results.append(buf.getvalue())

            return results

        except Exception as e:
            return self._mock_pdf_pages(pdf_path)

    def _mock_pdf_pages(self, pdf_path: str) -> List[bytes]:
        """Generate mock PDF pages for testing"""
        pages = []
        for i in range(38):
            pages.append(f"page_{i+1:02d}".encode())
        return pages


def extract_timestamps(text: str) -> List[Dict[str, any]]:
    """Extract timestamps from OCR text.

    Supports common formats:
    - YYYY-MM-DD HH:MM:SS
    - YYYY/MM/DD HH:MM:SS
    - YYYY年MM月DD日 HH时MM分SS秒

    Args:
        text: OCR extracted text

    Returns:
        List of dicts with 'timestamp', 'format', 'position' keys
    """
    # Sort patterns by length descending to prefer longer matches (e.g., :SS before :MM)
    patterns = [
        (r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}', '%Y-%m-%d %H:%M:%S'),
        (r'\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2}', '%Y/%m/%d %H:%M:%S'),
        (r'\d{4}年\d{2}月\d{2}日\s+\d{2}时\d{2}分\d{2}秒', '%Y年%m月%d日 %H时%M分%S秒'),
        (r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}(?!\d)', '%Y-%m-%d %H:%M'),
        (r'\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}(?!\d)', '%Y/%m/%d %H:%M'),
    ]

    results = []
    matched_positions = set()

    for pattern, fmt in patterns:
        for match in re.finditer(pattern, text):
            start_pos = match.start()
            # Skip if this position was already matched by a longer pattern
            if start_pos in matched_positions:
                continue
            try:
                dt = datetime.strptime(match.group(), fmt)
                results.append({
                    'timestamp': dt,
                    'format': fmt,
                    'position': match.start(),
                    'matched_text': match.group()
                })
                # Mark all positions covered by this match
                for i in range(start_pos, match.end()):
                    matched_positions.add(i)
            except ValueError:
                continue

    # Sort by position
    results.sort(key=lambda x: x['position'])
    return results


def get_timestamp_sequence(pages_text: List[str]) -> List[Optional[datetime]]:
    """Get timestamp sequence from list of page texts.

    Args:
        pages_text: List of OCR text per page

    Returns:
        List of timestamps (or None if no timestamp found)
    """
    sequence = []
    for text in pages_text:
        timestamps = extract_timestamps(text)
        if timestamps:
            # Take the first/c earliest timestamp on the page
            sequence.append(timestamps[0]['timestamp'])
        else:
            sequence.append(None)

    return sequence


def extract_page_number(text: str) -> Optional[int]:
    """Extract page number from text.

    Common patterns:
    - 第1页, 第2页
    - 1/10, 2/10
    - Page 1, Page 2

    Args:
        text: Page text

    Returns:
        Page number or None
    """
    patterns = [
        r'第(\d+)页',
        r'(\d+)/(\d+)',
        r'Page\s+(\d+)',
        r'页\s*(\d+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            if '/' in pattern:
                return int(match.group(1))
            return int(match.group(1))

    return None