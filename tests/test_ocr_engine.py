"""Tests for OCR Engine Module"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ocr_engine import (
    OCREngine,
    extract_timestamps,
    get_timestamp_sequence,
    extract_page_number,
)


def test_ocr_engine_init():
    """Test OCREngine initialization"""
    engine = OCREngine(use_mock=True)
    assert engine.use_mock is True
    assert engine._ocr_model is None


def test_ocr_engine_init_with_false():
    """Test OCREngine initialization with mock disabled"""
    engine = OCREngine(use_mock=False)
    assert engine.use_mock is False


def test_extract_text_from_image():
    """Test text extraction from image"""
    engine = OCREngine(use_mock=True)
    test_data = b'test_image_bytes'
    result = engine.extract_text_from_image(test_data)
    assert isinstance(result, str), "Should return string"
    assert len(result) > 0, "Should return non-empty text"


def test_pdf_to_pages_mock():
    """Test PDF to pages conversion with mock"""
    engine = OCREngine(use_mock=True)
    result = engine.pdf_to_pages('test.pdf')
    assert isinstance(result, list), "Should return list"
    assert len(result) == 38, "Mock should return 38 pages"


def test_extract_timestamps_simple():
    """Test timestamp extraction from simple text"""
    text = "入院日期: 2025-01-15 08:30:00"
    result = extract_timestamps(text)
    assert isinstance(result, list), "Should return list"
    assert len(result) >= 1, "Should find at least one timestamp"
    assert result[0]['timestamp'].year == 2025
    assert result[0]['timestamp'].month == 1
    assert result[0]['timestamp'].day == 15


def test_extract_timestamps_multiple():
    """Test extraction of multiple timestamps"""
    text = """
    入院日期: 2025-01-15 08:30:00
    手术日期: 2025-01-16 10:00:00
    出院日期: 2025-01-22 14:00:00
    """
    result = extract_timestamps(text)
    assert len(result) == 3, "Should find 3 timestamps"
    assert result[0]['timestamp'] < result[1]['timestamp']
    assert result[1]['timestamp'] < result[2]['timestamp']


def test_extract_timestamps_chinese_format():
    """Test Chinese format timestamp extraction"""
    text = "手术日期: 2025年01月16日 10时00分00秒"
    result = extract_timestamps(text)
    assert len(result) >= 1, "Should find Chinese format timestamp"
    assert result[0]['timestamp'].year == 2025


def test_extract_timestamps_no_timestamp():
    """Test text with no timestamps"""
    text = "这是一段没有时间戳的文本"
    result = extract_timestamps(text)
    assert isinstance(result, list), "Should return list"
    assert len(result) == 0, "Should return empty list"


def test_get_timestamp_sequence():
    """Test getting timestamp sequence from pages"""
    pages_text = [
        "第1页\n入院日期: 2025-01-15 08:30:00",
        "第2页\n手术日期: 2025-01-16 10:00:00",
        "第3页\n无时间戳",
    ]
    result = get_timestamp_sequence(pages_text)
    assert isinstance(result, list), "Should return list"
    assert len(result) == 3, "Should have 3 elements"
    assert result[0] is not None, "Page 1 should have timestamp"
    assert result[1] is not None, "Page 2 should have timestamp"
    assert result[2] is None, "Page 3 should be None"


def test_extract_page_number_pattern1():
    """Test page number extraction - Chinese pattern"""
    text = "第5页 病程记录"
    result = extract_page_number(text)
    assert result == 5, "Should extract page number 5"


def test_extract_page_number_pattern2():
    """Test page number extraction - fraction pattern"""
    text = "3/10 这是第3页"
    result = extract_page_number(text)
    assert result == 3, "Should extract page number 3"


def test_extract_page_number_pattern3():
    """Test page number extraction - English pattern"""
    text = "Page 7 内容"
    result = extract_page_number(text)
    assert result == 7, "Should extract page number 7"


def test_extract_page_number_no_match():
    """Test page number with no match"""
    text = "这是一段普通的文本"
    result = extract_page_number(text)
    assert result is None, "Should return None"


def test_ocr_engine_mock_fallback():
    """Test OCR engine fallback when model unavailable"""
    engine = OCREngine(use_mock=False)  # Try to use real OCR
    test_data = b'test'
    result = engine.extract_text_from_image(test_data)
    # Should fallback to mock when OCR unavailable
    assert isinstance(result, str), "Should still return string"


def test_timestamp_position_order():
    """Test that timestamps are sorted by position"""
    text = "出院日期: 2025-01-22 14:00:00 入院日期: 2025-01-15 08:30:00"
    result = extract_timestamps(text)
    assert len(result) == 2, "Should find 2 timestamps"
    # Later timestamp should come first in results (sorted by position)
    assert result[0]['position'] < result[1]['position']


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])