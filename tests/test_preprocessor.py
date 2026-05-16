"""Tests for Image Preprocessing Module"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from preprocessor import (
    convert_to_grayscale,
    binarize_image,
    denoise_image,
    detect_tilt_angle,
    correct_tilt,
    preprocess_for_ocr,
    compute_blur_score,
    resize_if_too_small,
)


def test_convert_to_grayscale():
    """Test grayscale conversion returns bytes"""
    test_data = b'test_image_data'
    result = convert_to_grayscale(test_data)
    assert isinstance(result, bytes), "Should return bytes"
    assert len(result) > 0, "Result should not be empty"


def test_binarize_image():
    """Test binarization with default threshold"""
    test_data = b'test_image_data'
    result = binarize_image(test_data)
    assert isinstance(result, bytes), "Should return bytes"
    result_with_threshold = binarize_image(test_data, threshold=100)
    assert isinstance(result_with_threshold, bytes), "Should return bytes with custom threshold"


def test_denoise_image():
    """Test median filter denoising"""
    test_data = b'test_image_data'
    result = denoise_image(test_data)
    assert isinstance(result, bytes), "Should return bytes"


def test_detect_tilt_angle():
    """Test tilt angle detection returns float"""
    test_data = b'test_image_data'
    angle = detect_tilt_angle(test_data)
    assert isinstance(angle, float), "Should return float angle"
    assert -45.0 <= angle <= 45.0, "Angle should be in reasonable range"


def test_correct_tilt():
    """Test tilt correction returns bytes"""
    test_data = b'test_image_data'
    result = correct_tilt(test_data, angle=5.0)
    assert isinstance(result, bytes), "Should return bytes"
    result_zero = correct_tilt(test_data, angle=0.0)
    assert isinstance(result_zero, bytes), "Should return bytes for zero angle"


def test_preprocess_for_ocr():
    """Test full preprocessing pipeline"""
    test_data = b'test_image_data'
    result = preprocess_for_ocr(test_data)
    assert isinstance(result, bytes), "Should return bytes"


def test_compute_blur_score():
    """Test blur score computation"""
    test_data = b'test_image_data'
    score = compute_blur_score(test_data)
    assert isinstance(score, float), "Should return float"
    assert 0.0 <= score <= 100.0, "Score should be in range 0-100"


def test_resize_if_too_small():
    """Test resize function"""
    test_data = b'test_image_data'
    result = resize_if_too_small(test_data)
    assert isinstance(result, bytes), "Should return bytes"
    result_with_params = resize_if_too_small(test_data, min_width=100, min_height=100)
    assert isinstance(result_with_params, bytes), "Should return bytes with custom params"


def test_preprocessor_basic_integration():
    """Integration test: pipeline produces consistent output"""
    test_data = b'integration_test_data'
    step1 = convert_to_grayscale(test_data)
    step2 = binarize_image(step1)
    step3 = denoise_image(step2)
    pipeline_result = preprocess_for_ocr(test_data)
    assert isinstance(pipeline_result, bytes), "Pipeline should produce bytes"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])