"""Timestamp Gap Detection Module for Paperless QC.

Detects potential missing pages based on timestamp discontinuities
between consecutive pages in a medical record.

Algorithm: Calculate time differences between adjacent page timestamps.
If difference exceeds threshold (default 30 minutes), mark as suspicious gap.
"""

from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta


class TimestampGapDetector:
    """Detects missing pages based on timestamp discontinuities."""

    def __init__(self, gap_threshold_minutes: int = 30):
        """Initialize detector.

        Args:
            gap_threshold_minutes: Minimum time gap to flag as suspicious (default 30 min)
        """
        self.gap_threshold = timedelta(minutes=gap_threshold_minutes)

    def detect_timespan_gaps(
        self,
        page_timestamps: List[Optional[datetime]]
    ) -> List[Dict[str, any]]:
        """Detect timestamp gaps in page sequence.

        Compares adjacent timestamps. If difference exceeds threshold,
        flags the later page as potentially following a missing page.

        Args:
            page_timestamps: List of timestamps per page (None = no timestamp found)

        Returns:
            List of gap info dicts with:
                - page_index: index of the page after the gap
                - gap_minutes: gap duration in minutes
                - confidence: 0.0-1.0 based on gap magnitude
        """
        gaps = []
        prev_ts = None
        prev_idx = None

        for i, ts in enumerate(page_timestamps):
            if ts is None:
                continue

            if prev_ts is not None:
                delta = ts - prev_ts
                if delta > self.gap_threshold:
                    gap_minutes = delta.total_seconds() / 60
                    # Confidence increases with gap magnitude, maxes out at 120 min
                    confidence = min(1.0, gap_minutes / 120.0)
                    gaps.append({
                        'page_index': i,
                        'previous_page_index': prev_idx,
                        'gap_minutes': gap_minutes,
                        'previous_timestamp': prev_ts,
                        'current_timestamp': ts,
                        'confidence': confidence,
                    })

            prev_ts = ts
            prev_idx = i

        return gaps

    def get_missing_page_ranges(
        self,
        page_timestamps: List[Optional[datetime]]
    ) -> List[Dict[str, any]]:
        """Get ranges of potentially missing pages.

        Args:
            page_timestamps: List of timestamps per page

        Returns:
            List of missing range dicts with:
                - start_page: first page after gap
                - end_page: last page before next valid timestamp (None = unknown)
                - gap_minutes: time gap duration
        """
        gaps = self.detect_timespan_gaps(page_timestamps)
        ranges = []

        for gap in gaps:
            start_page = gap['page_index']
            # We don't know how many pages are missing, so end_page is None
            # In real implementation, could estimate based on typical page duration
            ranges.append({
                'start_page': start_page,
                'end_page': None,  # Unknown - need further analysis
                'gap_minutes': gap['gap_minutes'],
                'confidence': gap['confidence'],
            })

        return ranges

    def is_page_suspicious(
        self,
        page_index: int,
        page_timestamps: List[Optional[datetime]]
    ) -> Tuple[bool, Optional[str]]:
        """Check if a specific page is suspicious.

        Args:
            page_index: Page index to check
            page_timestamps: Full page timestamp sequence

        Returns:
            Tuple of (is_suspicious, reason)
        """
        gaps = self.detect_timespan_gaps(page_timestamps)

        for gap in gaps:
            if gap['page_index'] == page_index:
                reason = f"Timestamp gap of {gap['gap_minutes']:.0f} minutes from page {gap['previous_page_index']}"
                return True, reason

        return False, None


def detect_timestamp_gaps(
    timestamps: List[datetime],
    threshold_minutes: int = 30
) -> List[Dict[str, any]]:
    """Convenience function for gap detection.

    Args:
        timestamps: List of datetime objects (should already filter None)
        threshold_minutes: Gap threshold in minutes

    Returns:
        List of gap info dicts
    """
    detector = TimestampGapDetector(gap_threshold_minutes=threshold_minutes)
    return detector.detect_timespan_gaps(timestamps)


def estimate_missing_pages(
    gap_minutes: float,
    avg_page_duration_minutes: float = 5.0
) -> int:
    """Estimate number of missing pages based on time gap.

    Args:
        gap_minutes: Time gap in minutes
        avg_page_duration_minutes: Average time per page (default 5 min)

    Returns:
        Estimated number of missing pages
    """
    if avg_page_duration_minutes <= 0:
        return 0
    return max(1, int(round(gap_minutes / avg_page_duration_minutes)))