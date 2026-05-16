"""Tests for Image Quality Scoring Module"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from quality_scorer import (
    QualityScorer,
    score_image,
)


def test_scorer_init_default():
    """Test scorer initialization with defaults"""
    scorer = QualityScorer()
    assert scorer.dpi_threshold == 150
    assert scorer.blur_threshold == 100.0
    assert scorer.tilt_threshold == 5.0


def test_scorer_init_custom():
    """Test scorer initialization with custom thresholds"""
    scorer = QualityScorer(dpi_threshold=200, blur_threshold=150.0, tilt_threshold=3.0)
    assert scorer.dpi_threshold == 200
    assert scorer.blur_threshold == 150.0
    assert scorer.tilt_threshold == 3.0


def test_score_resolution():
    """Test resolution scoring"""
    scorer = QualityScorer()

    # High resolution (>=300 DPI) - full score
    assert scorer.score_resolution(300) == 100.0
    assert scorer.score_resolution(350) == 100.0

    # Good resolution (200-300 DPI)
    result = scorer.score_resolution(200)
    assert 75.0 <= result <= 85.0

    # Acceptable resolution (150-200 DPI)
    result = scorer.score_resolution(150)
    assert 55.0 <= result <= 65.0

    # Low resolution (72-150 DPI)
    result = scorer.score_resolution(100)
    assert 38.0 <= result <= 45.0

    # Very low resolution (<72 DPI)
    result = scorer.score_resolution(50)
    assert result < 25.0


def test_score_blur():
    """Test blur scoring"""
    scorer = QualityScorer()

    # Very sharp (variance >= 2x threshold)
    result = scorer.score_blur(200.0)
    assert result == 100.0

    # Sharp (variance >= threshold)
    result = scorer.score_blur(100.0)
    assert 55.0 <= result <= 65.0

    # Moderate blur (0.5x - 1x threshold)
    result = scorer.score_blur(50.0)
    assert 25.0 <= result <= 35.0

    # Severe blur (<0.5x threshold)
    result = scorer.score_blur(20.0)
    assert result < 25.0

    # Zero variance
    result = scorer.score_blur(0.0)
    assert result == 0.0


def test_score_tilt():
    """Test tilt scoring"""
    scorer = QualityScorer()

    # No tilt - full score
    assert scorer.score_tilt(0.0) == 100.0

    # Minimal tilt (<=1 degree) - full score
    assert scorer.score_tilt(0.5) == 100.0

    # Acceptable tilt (<=threshold)
    result = scorer.score_tilt(3.0)
    assert 85.0 <= result <= 95.0

    # Moderate tilt (threshold to 2x threshold)
    result = scorer.score_tilt(8.0)
    assert 20.0 <= result <= 50.0

    # Severe tilt (>2x threshold)
    result = scorer.score_tilt(15.0)
    assert result < 20.0


def test_compute_overall_score():
    """Test weighted overall score computation"""
    scorer = QualityScorer()

    # Perfect scores
    overall = scorer.compute_overall_score(100.0, 100.0, 100.0)
    assert overall == 100.0

    # All zero
    overall = scorer.compute_overall_score(0.0, 0.0, 0.0)
    assert overall == 0.0

    # Weighted: blur (40%) has most impact
    overall = scorer.compute_overall_score(100.0, 0.0, 100.0)
    # 100*0.3 + 0*0.4 + 100*0.3 = 60
    assert overall == 60.0

    # Test actual calculation: 100*0.3 + 0*0.4 + 100*0.3 = 60
    overall = scorer.compute_overall_score(100.0, 0.0, 100.0)
    assert overall == 60.0

    # Mixed scores
    overall = scorer.compute_overall_score(80.0, 60.0, 100.0)
    expected = 80.0 * 0.30 + 60.0 * 0.40 + 100.0 * 0.30
    assert abs(overall - expected) < 0.01


def test_score_image_quality_with_cached_values():
    """Test scoring with pre-computed values"""
    scorer = QualityScorer()

    result = scorer.score_image_quality(
        "dummy_path.png",
        dpi=200.0,
        laplacian_variance=150.0,
        tilt_angle=2.0,
    )

    assert 'resolution_score' in result
    assert 'blur_score' in result
    assert 'tilt_score' in result
    assert 'overall_score' in result
    assert 'dpi' in result
    assert 'laplacian_variance' in result
    assert 'tilt_angle' in result

    assert result['dpi'] == 200.0
    assert result['laplacian_variance'] == 150.0
    assert result['tilt_angle'] == 2.0

    # Resolution score at 200 DPI
    assert 75.0 <= result['resolution_score'] <= 85.0
    # Blur score at 150.0 variance (1.5x threshold)
    assert result['blur_score'] > 50.0
    # Tilt score at 2 degrees
    assert result['tilt_score'] >= 90.0


def test_score_image_quality_with_file():
    """Test scoring when file exists (uses mock values)"""
    scorer = QualityScorer()

    # Create a temporary dummy file for testing
    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        f.write(b'fake_image_data')
        temp_path = f.name

    try:
        result = scorer.score_image_quality(temp_path)

        assert 'resolution_score' in result
        assert 'overall_score' in result
        assert 0.0 <= result['overall_score'] <= 100.0
    finally:
        os.unlink(temp_path)


def test_score_image_convenience_function():
    """Test convenience function"""
    result = score_image("dummy_path.png", dpi=300, laplacian_variance=200, tilt_angle=0)

    assert 'overall_score' in result
    assert result['overall_score'] == 100.0  # All perfect


def test_blur_edge_cases():
    """Test blur scoring edge cases"""
    scorer = QualityScorer()

    # Exactly at threshold
    result = scorer.score_blur(100.0)
    assert 55.0 <= result <= 65.0

    # Exactly at 0.5x threshold
    result = scorer.score_blur(50.0)
    assert 25.0 <= result <= 35.0

    # Exactly at 2x threshold (cap)
    result = scorer.score_blur(200.0)
    assert result == 100.0


def test_resolution_edge_cases():
    """Test resolution scoring edge cases"""
    scorer = QualityScorer()

    # Exactly at thresholds
    assert scorer.score_resolution(300) == 100.0
    assert scorer.score_resolution(200) >= 75.0
    assert scorer.score_resolution(150) >= 55.0
    assert scorer.score_resolution(72) >= 25.0


def test_tilt_edge_cases():
    """Test tilt scoring edge cases"""
    scorer = QualityScorer()

    # Exactly at thresholds
    assert scorer.score_tilt(0.0) == 100.0
    assert scorer.score_tilt(1.0) == 100.0
    assert scorer.score_tilt(5.0) >= 50.0
    assert scorer.score_tilt(10.0) < 50.0


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])