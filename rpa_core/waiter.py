"""Smart polling wait utilities with exponential backoff."""

import time
import random
from collections.abc import Callable
from typing import Any

from .config import RPAConfig
from .logger import get_logger
from .vision import VisionSystem, Box

logger = get_logger(__name__)


class Waiter:
    def __init__(self, config: RPAConfig, vision: VisionSystem,
                 window_manager=None):
        self.config = config
        self.vision = vision
        self.wm = window_manager

    def _adaptive_interval(self, elapsed: float) -> float:
        """Shorter interval for short waits, longer for long waits."""
        if elapsed < 2.0:
            return 0.25
        elif elapsed < 10.0:
            return 0.5
        else:
            return 1.0

    def sleep(self, seconds: float, randomize: bool = True):
        if randomize:
            seconds = seconds * random.uniform(0.8, 1.2)
        time.sleep(max(0.05, seconds))

    def wait_for(self, condition: Callable[[], Any],
                 timeout: float | None = None,
                 interval: float | None = None,
                 description: str = "") -> Any:
        """Poll a condition until it returns a truthy value."""
        timeout = timeout or self.config.default_timeout
        deadline = time.time() + timeout
        start = time.time()

        while time.time() < deadline:
            try:
                result = condition()
                if result:
                    return result
            except Exception as e:
                logger.debug(f"Condition check failed: {e}")

            elapsed = time.time() - start
            wait = interval or self._adaptive_interval(elapsed)
            time.sleep(wait)

        logger.warning(f"Timeout ({timeout}s) waiting for: {description or condition.__name__}")
        return None

    def wait_for_window(self, title: str | None = None,
                        class_name: str | None = None,
                        timeout: float | None = None) -> int | None:
        """Wait for a window matching criteria to appear."""
        if self.wm is None:
            raise RuntimeError("Waiter needs a WindowManager for wait_for_window")

        timeout = timeout or self.config.default_timeout
        desc = f"window(title='{title}', class='{class_name}')"

        def _check():
            return self.wm.find_window(title=title, class_name=class_name)

        return self.wait_for(_check, timeout=timeout, description=desc)

    def wait_for_image(self, image_path: str, timeout: float | None = None,
                       confidence: float | None = None,
                       region: tuple | None = None) -> Box | None:
        """Wait for an image to appear on screen."""
        timeout = timeout or self.config.default_timeout
        desc = f"image('{image_path}')"

        def _check():
            return self.vision.locate(image_path, region=region,
                                      confidence=confidence)

        return self.wait_for(_check, timeout=timeout, description=desc)

    def wait_for_image_gone(self, image_path: str,
                            timeout: float | None = None):
        """Wait for an image to disappear from screen."""
        timeout = timeout or self.config.default_timeout
        desc = f"image_gone('{image_path}')"

        def _check():
            return not self.vision.exists(image_path)

        self.wait_for(_check, timeout=timeout, description=desc)

    def wait_for_stable_image(self, image_path: str,
                              timeout: float | None = None,
                              stable_count: int = 3,
                              confidence: float | None = None) -> Box | None:
        """Wait for an image to appear and stabilize (same position N times)."""
        timeout = timeout or self.config.default_timeout
        deadline = time.time() + timeout
        last_box: Box | None = None
        stability = 0

        while time.time() < deadline:
            box = self.vision.locate(image_path, confidence=confidence)
            if box and last_box and abs(box.left - last_box.left) <= 2 and abs(
                    box.top - last_box.top) <= 2:
                stability += 1
                if stability >= stable_count:
                    return box
            elif box:
                stability = 1
            else:
                stability = 0
            last_box = box
            time.sleep(0.3)

        logger.warning(f"Image '{image_path}' did not stabilize within {timeout}s")
        return None
