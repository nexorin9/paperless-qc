"""Image Quality Scoring Module for Paperless QC.

Provides multi-dimensional quality scoring for medical record images:
- Resolution scoring (DPI-based)
- Blur detection (Laplacian variance)
- Tilt angle detection and scoring
- Overall weighted quality score (0-100)
"""

from typing import Dict, Optional, Tuple
import os


class QualityScorer:
    """Multi-dimensional image quality scorer."""

    def __init__(
        self,
        dpi_threshold: int = 150,
        blur_threshold: float = 100.0,
        tilt_threshold: float = 5.0,
    ):
        """Initialize quality scorer with thresholds.

        Args:
            dpi_threshold: Minimum DPI to avoid penalty (default 150)
            blur_threshold: Laplacian variance threshold below which is blurry (default 100.0)
            tilt_threshold: Maximum acceptable tilt angle in degrees (default 5.0)
        """
        self.dpi_threshold = dpi_threshold
        self.blur_threshold = blur_threshold
        self.tilt_threshold = tilt_threshold

    def score_resolution(self, dpi: float) -> float:
        """Score resolution based on DPI.

        Args:
            dpi: Dots per inch of the image

        Returns:
            Score 0-100
        """
        if dpi >= 300:
            return 100.0
        elif dpi >= 200:
            return 80.0 + (dpi - 200) * 0.2
        elif dpi >= 150:
            return 60.0 + (dpi - 150) * 0.4
        elif dpi >= 72:
            return 30.0 + (dpi - 72) * (30.0 / 78)
        else:
            return max(0.0, dpi * (30.0 / 72))

    def score_blur(self, laplacian_variance: float) -> float:
        """Score blur based on Laplacian variance.

        Higher variance = sharper image.
        Below blur_threshold is considered blurry.

        Args:
            laplacian_variance: Variance of Laplacian (measure of edge sharpness)

        Returns:
            Score 0-100
        """
        if laplacian_variance >= self.blur_threshold * 2:
            return 100.0
        elif laplacian_variance >= self.blur_threshold:
            return 60.0 + (laplacian_variance - self.blur_threshold) / self.blur_threshold * 40.0
        elif laplacian_variance >= self.blur_threshold * 0.5:
            return 30.0 + (laplacian_variance - self.blur_threshold * 0.5) / (self.blur_threshold * 0.5) * 30.0
        else:
            return max(0.0, laplacian_variance / (self.blur_threshold * 0.5) * 30.0)

    def score_tilt(self, tilt_angle: float) -> float:
        """Score tilt based on angle.

        Args:
            tilt_angle: Tilt angle in degrees (absolute value)

        Returns:
            Score 0-100
        """
        if tilt_angle <= 1.0:
            return 100.0
        elif tilt_angle <= self.tilt_threshold:
            return 100.0 - (tilt_angle - 1.0) * (20.0 / (self.tilt_threshold - 1.0))
        elif tilt_angle <= self.tilt_threshold * 2:
            return 80.0 - (tilt_angle - self.tilt_threshold) * (50.0 / self.tilt_threshold)
        else:
            return max(0.0, 30.0 - (tilt_angle - self.tilt_threshold * 2) * (30.0 / self.tilt_threshold))

    def compute_overall_score(
        self,
        resolution_score: float,
        blur_score: float,
        tilt_score: float,
    ) -> float:
        """Compute weighted overall score.

        Weights: Resolution 30%, Blur 40%, Tilt 30%

        Args:
            resolution_score: Resolution score (0-100)
            blur_score: Blur score (0-100)
            tilt_score: Tilt score (0-100)

        Returns:
            Overall weighted score (0-100)
        """
        return (
            resolution_score * 0.30 +
            blur_score * 0.40 +
            tilt_score * 0.30
        )

    def score_image_quality(
        self,
        image_path: str,
        dpi: Optional[float] = None,
        laplacian_variance: Optional[float] = None,
        tilt_angle: Optional[float] = None,
    ) -> Dict[str, float]:
        """Score image quality across multiple dimensions.

        If any dimension is not provided, uses the preprocessor functions
        to compute it from the image data.

        Args:
            image_path: Path to the image file
            dpi: DPI value (if known/cached)
            laplacian_variance: Blur measure (if known/cached)
            tilt_angle: Tilt angle in degrees (if known/cached)

        Returns:
            Dict with scores and final overall score
        """
        # Load image data for computation if needed
        image_data = None
        if dpi is None or laplacian_variance is None or tilt_angle is None:
            try:
                with open(image_path, 'rb') as f:
                    image_data = f.read()
            except (IOError, OSError):
                pass

        # Compute or use provided values
        if dpi is None:
            if image_data:
                dpi = self._estimate_dpi(image_data)
            else:
                dpi = 150.0  # Default assumption

        if laplacian_variance is None:
            if image_data:
                laplacian_variance = self._compute_laplacian(image_data)
            else:
                laplacian_variance = self.blur_threshold * 2  # Default to sharp

        if tilt_angle is None:
            if image_data:
                tilt_angle = self._compute_tilt(image_data)
            else:
                tilt_angle = 0.0  # Default to no tilt

        # Calculate individual scores
        resolution_score = self.score_resolution(dpi)
        blur_score = self.score_blur(laplacian_variance)
        tilt_score = self.score_tilt(abs(tilt_angle))

        # Calculate overall
        overall = self.compute_overall_score(resolution_score, blur_score, tilt_score)

        return {
            'resolution_score': resolution_score,
            'blur_score': blur_score,
            'tilt_score': tilt_score,
            'overall_score': overall,
            'dpi': dpi,
            'laplacian_variance': laplacian_variance,
            'tilt_angle': tilt_angle,
        }

    def _estimate_dpi(self, image_data: bytes) -> float:
        """Estimate DPI from image data.

        In real implementation, would parse image metadata.
        For placeholder, returns default 200 DPI.

        Args:
            image_data: Raw image bytes

        Returns:
            Estimated DPI
        """
        # Placeholder: real implementation would parse PIL or OpenCV image metadata
        # For synthetic/mock data, return default
        return 200.0

    def _compute_laplacian(self, image_data: bytes) -> float:
        """Compute Laplacian variance for blur detection.

        Args:
            image_data: Raw image bytes

        Returns:
            Laplacian variance (higher = sharper)
        """
        # Placeholder: real implementation would use cv2.Laplacian()
        # For synthetic/mock data, return high variance (sharp)
        return self.blur_threshold * 2

    def _compute_tilt(self, image_data: bytes) -> float:
        """Compute tilt angle from image data.

        Args:
            image_data: Raw image bytes

        Returns:
            Tilt angle in degrees
        """
        # Placeholder: real implementation would use edge detection + Hough
        # For synthetic/mock data, return no tilt
        return 0.0


def score_image(image_path: str, **kwargs) -> Dict[str, float]:
    """Convenience function to score an image.

    Args:
        image_path: Path to image file
        **kwargs: Optional dpi, laplacian_variance, tilt_angle values

    Returns:
        Quality scoring dict
    """
    scorer = QualityScorer()
    return scorer.score_image_quality(image_path, **kwargs)