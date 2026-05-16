"""Tests for Timestamp Gap Detection Module"""

import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from timestamp_detector import (
    TimestampGapDetector,
    detect_timestamp_gaps,
    estimate_missing_pages,
)


def test_detector_init_default():
    """Test detector initialization with defaults"""
    detector = TimestampGapDetector()
    assert detector.gap_threshold == timedelta(minutes=30)


def test_detector_init_custom():
    """Test detector initialization with custom threshold"""
    detector = TimestampGapDetector(gap_threshold_minutes=45)
    assert detector.gap_threshold == timedelta(minutes=45)


def test_no_gaps_normal_sequence():
    """Test no gaps detected in normal sequence"""
    detector = TimestampGapDetector()
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 8, 5),
        datetime(2025, 1, 15, 8, 10),
        datetime(2025, 1, 15, 8, 15),
    ]
    result = detector.detect_timespan_gaps(timestamps)
    assert len(result) == 0, "No gaps in normal sequence"


def test_single_gap_detected():
    """Test single gap detection"""
    detector = TimestampGapDetector()
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 8, 30),  # 30 min gap - exactly at threshold
        datetime(2025, 1, 15, 9, 0),
    ]
    result = detector.detect_timespan_gaps(timestamps)
    # At exactly threshold, not flagged (need > threshold)
    assert len(result) == 0, "30 min gap is at threshold, not flagged"

    # Now add slightly more
    timestamps_with_gap = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 8, 31),  # 31 min gap - exceeds threshold
        datetime(2025, 1, 15, 9, 0),
    ]
    result = detector.detect_timespan_gaps(timestamps_with_gap)
    assert len(result) == 1, "Should detect one gap"
    assert result[0]['page_index'] == 1
    assert result[0]['gap_minutes'] == 31.0


def test_multiple_gaps_detected():
    """Test multiple gaps detection"""
    detector = TimestampGapDetector()
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 9, 0),   # 60 min gap (>30 min threshold)
        datetime(2025, 1, 15, 9, 30),  # 30 min gap (at threshold, NOT flagged)
        datetime(2025, 1, 15, 11, 0),  # 90 min gap (>30 min threshold)
        datetime(2025, 1, 15, 12, 0),  # 60 min gap (>30 min threshold)
    ]
    result = detector.detect_timespan_gaps(timestamps)
    # Should detect 3 gaps: pages 1 (60min), 3 (90min), 4 (60min)
    # Page 2 gap is 30min exactly at threshold, not flagged
    assert len(result) == 3, f"Should detect 3 gaps, got {len(result)}: {result}"
    assert result[0]['page_index'] == 1
    assert result[1]['page_index'] == 3
    assert result[2]['page_index'] == 4


def test_gap_with_none_timestamps():
    """Test gap detection with None values in sequence"""
    detector = TimestampGapDetector()
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        None,  # Missing timestamp
        None,  # Missing timestamp
        datetime(2025, 1, 15, 10, 0),  # Large gap but via None
    ]
    result = detector.detect_timespan_gaps(timestamps)
    # Should only compare consecutive non-None timestamps
    assert len(result) == 1, "Should detect gap from page 0 to page 3"


def test_confidence_calculation():
    """Test confidence increases with gap magnitude"""
    detector = TimestampGapDetector()

    # 60 min gap -> confidence should be ~0.5
    timestamps_60 = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 9, 0),
    ]
    result_60 = detector.detect_timespan_gaps(timestamps_60)
    assert len(result_60) == 1
    assert 0.4 < result_60[0]['confidence'] < 0.6

    # 120 min gap -> confidence should be 1.0 (capped)
    timestamps_120 = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 10, 0),
    ]
    result_120 = detector.detect_timespan_gaps(timestamps_120)
    assert len(result_120) == 1
    assert result_120[0]['confidence'] == 1.0


def test_get_missing_page_ranges():
    """Test missing page range estimation"""
    detector = TimestampGapDetector()
    # Only one gap: from page 0 (8:00) to page 1 (10:00) = 120 min gap
    # Page 2 (12:00) has 120 min from page 1 too, so that's another gap
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 10, 0),  # 120 min gap from page 0
        datetime(2025, 1, 15, 10, 15), # 15 min from page 1, no gap
    ]
    ranges = detector.get_missing_page_ranges(timestamps)
    assert len(ranges) == 1, f"Should have one range, got {len(ranges)}: {ranges}"
    assert ranges[0]['start_page'] == 1
    assert ranges[0]['gap_minutes'] == 120.0


def test_is_page_suspicious():
    """Test individual page suspicion check"""
    detector = TimestampGapDetector()
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 10, 0),
        datetime(2025, 1, 15, 10, 30),
    ]

    is_suspicious, reason = detector.is_page_suspicious(1, timestamps)
    assert is_suspicious is True
    assert "120" in reason

    is_suspicious, reason = detector.is_page_suspicious(0, timestamps)
    assert is_suspicious is False


def test_detect_timestamp_gaps_convenience():
    """Test convenience function"""
    timestamps = [
        datetime(2025, 1, 15, 8, 0),
        datetime(2025, 1, 15, 10, 0),
    ]
    result = detect_timestamp_gaps(timestamps, threshold_minutes=30)
    assert len(result) == 1, "Should detect gap"


def test_estimate_missing_pages():
    """Test missing page estimation"""
    # With 5 min avg duration and 60 min gap -> ~12 pages
    result = estimate_missing_pages(60.0, avg_page_duration_minutes=5.0)
    assert result == 12

    # Edge case: zero duration
    result = estimate_missing_pages(60.0, avg_page_duration_minutes=0.0)
    assert result == 0

    # Small gap
    result = estimate_missing_pages(3.0, avg_page_duration_minutes=5.0)
    assert result == 1  # At least 1 page


def test_empty_timestamps():
    """Test with empty timestamp list"""
    detector = TimestampGapDetector()
    result = detector.detect_timespan_gaps([])
    assert len(result) == 0


def test_single_timestamp():
    """Test with single timestamp"""
    detector = TimestampGapDetector()
    timestamps = [datetime(2025, 1, 15, 8, 0)]
    result = detector.detect_timespan_gaps(timestamps)
    assert len(result) == 0


def test_all_none_timestamps():
    """Test with all None timestamps"""
    detector = TimestampGapDetector()
    timestamps = [None, None, None]
    result = detector.detect_timespan_gaps(timestamps)
    assert len(result) == 0


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])