"""Image recognition and OCR using OpenCV and pyscreeze."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .config import RPAConfig
from .logger import get_logger

logger = get_logger(__name__)


class Box:
    """Rectangle region. Mirrors pyscreeze.Box for compatibility."""
    def __init__(self, left: int, top: int, width: int, height: int):
        self.left = left
        self.top = top
        self.width = width
        self.height = height

    @property
    def center(self) -> tuple[int, int]:
        return (self.left + self.width // 2, self.top + self.height // 2)

    @property
    def center_x(self) -> int:
        return self.left + self.width // 2

    @property
    def center_y(self) -> int:
        return self.top + self.height // 2

    def __repr__(self):
        return f"Box(left={self.left}, top={self.top}, width={self.width}, height={self.height})"


class VisionSystem:
    def __init__(self, config: RPAConfig | None = None):
        self.config = config or RPAConfig
        self._ocr_available: bool | None = None

    # --- Screenshot ---

    def screenshot(self, region: tuple[int, int, int, int] | None = None) -> Image.Image:
        """Take a screenshot. region = (left, top, width, height)."""
        import pyscreeze
        if region:
            return pyscreeze.screenshot(region=region)
        return pyscreeze.screenshot()

    def screenshot_window(self, hwnd: int) -> Image.Image | None:
        """Screenshot a specific window by hwnd."""
        import win32gui
        try:
            rect = win32gui.GetWindowRect(hwnd)
            return self.screenshot(region=rect)
        except Exception as e:
            logger.warning(f"Failed to screenshot window {hwnd}: {e}")
            return None

    # --- Image Recognition ---

    def locate(self, image_path: str | Path,
               region: tuple[int, int, int, int] | None = None,
               confidence: float | None = None,
               grayscale: bool | None = None) -> Box | None:
        """Find a single instance of the needle image in the haystack (screen)."""
        confidence = confidence or self.config.confidence_threshold
        grayscale = grayscale if grayscale is not None else self.config.grayscale

        image_path = Path(image_path)
        if not image_path.exists():
            logger.error(f"Reference image not found: {image_path}")
            return None

        haystack = self.screenshot(region=region)
        haystack_cv = cv2.cvtColor(np.array(haystack), cv2.COLOR_RGB2BGR)
        needle = cv2.imread(str(image_path), cv2.IMREAD_COLOR)

        if grayscale:
            haystack_cv = cv2.cvtColor(haystack_cv, cv2.COLOR_BGR2GRAY)
            needle = cv2.cvtColor(needle, cv2.COLOR_BGR2GRAY)

        result = cv2.matchTemplate(haystack_cv, needle, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val < confidence:
            logger.debug(f"Image match confidence {max_val:.3f} < threshold {confidence}")
            return None

        h, w = needle.shape[:2]
        left = max_loc[0] + (region[0] if region else 0)
        top = max_loc[1] + (region[1] if region else 0)
        return Box(left, top, w, h)

    def locate_all(self, image_path: str | Path,
                   region: tuple[int, int, int, int] | None = None,
                   confidence: float | None = None) -> list[Box]:
        """Find all instances of the needle image."""
        confidence = confidence or self.config.confidence_threshold

        image_path = Path(image_path)
        if not image_path.exists():
            logger.error(f"Reference image not found: {image_path}")
            return []

        haystack = self.screenshot(region=region)
        haystack_cv = cv2.cvtColor(np.array(haystack), cv2.COLOR_RGB2BGR)
        needle = cv2.imread(str(image_path), cv2.IMREAD_COLOR)

        if self.config.grayscale:
            haystack_cv = cv2.cvtColor(haystack_cv, cv2.COLOR_BGR2GRAY)
            needle = cv2.cvtColor(needle, cv2.COLOR_BGR2GRAY)

        result = cv2.matchTemplate(haystack_cv, needle, cv2.TM_CCOEFF_NORMED)
        h, w = needle.shape[:2]
        locations = np.where(result >= confidence)

        boxes: list[Box] = []
        offset_x = region[0] if region else 0
        offset_y = region[1] if region else 0
        for pt in zip(*locations[::-1]):
            boxes.append(Box(pt[0] + offset_x, pt[1] + offset_y, w, h))
        return boxes

    def locate_center(self, image_path: str | Path, **kwargs) -> tuple[int, int] | None:
        """Find the center point of the needle image."""
        box = self.locate(image_path, **kwargs)
        return box.center if box else None

    def find(self, image_path: str | Path, **kwargs) -> tuple[int, int] | None:
        """Convenience: locate_center."""
        return self.locate_center(image_path, **kwargs)

    def find_all(self, image_path: str | Path, **kwargs) -> list[tuple[int, int]]:
        """Convenience: centers of all matches."""
        boxes = self.locate_all(image_path, **kwargs)
        return [b.center for b in boxes]

    def exists(self, image_path: str | Path, **kwargs) -> bool:
        """Check if image exists on screen."""
        return self.locate(image_path, **kwargs) is not None

    # --- Pixel ---

    def pixel_color(self, x: int, y: int) -> tuple[int, int, int]:
        """Get RGB color at a pixel."""
        import pyscreeze
        return pyscreeze.pixel(x, y)

    def pixel_matches(self, x: int, y: int,
                      expected: tuple[int, int, int],
                      tolerance: int = 10) -> bool:
        """Check if pixel color matches expected within tolerance."""
        r, g, b = self.pixel_color(x, y)
        er, eg, eb = expected
        return (abs(r - er) <= tolerance and
                abs(g - eg) <= tolerance and
                abs(b - eb) <= tolerance)

    # --- OCR ---

    @property
    def ocr_available(self) -> bool:
        if self._ocr_available is None:
            try:
                import pytesseract
                pytesseract.get_tesseract_version()
                self._ocr_available = True
            except Exception:
                self._ocr_available = False
        return self._ocr_available

    def ocr(self, region: tuple[int, int, int, int] | None = None,
            lang: str = 'chi_sim+eng') -> str:
        """Extract text from screen region using OCR."""
        if not self.ocr_available:
            raise NotImplementedError(
                "pytesseract is not installed or Tesseract OCR is not configured. "
                "Install from: https://github.com/UB-Mannheim/tesseract/wiki"
            )
        import pytesseract
        img = self.screenshot(region=region)
        return pytesseract.image_to_string(img, lang=lang).strip()
