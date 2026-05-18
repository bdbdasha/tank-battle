"""Error handling with retry decorators and error screenshots."""

import time
import functools
from collections.abc import Callable
from pathlib import Path
from typing import Any

from .config import RPAConfig
from .logger import get_logger

logger = get_logger(__name__)


class RPAActionError(Exception):
    """Base exception for RPA action failures."""
    def __init__(self, message: str, screenshot_path: str | None = None):
        super().__init__(message)
        self.message = message
        self.screenshot_path = screenshot_path


class WindowNotFoundError(RPAActionError):
    pass


class ImageNotFoundError(RPAActionError):
    pass


class TimeoutError(RPAActionError):
    pass


class ErrorHandler:
    def __init__(self, config: RPAConfig, vision=None):
        self.config = config
        self.vision = vision

    def capture_error_context(self, name: str) -> str | None:
        """Take a screenshot for error context. Returns path or None."""
        if not self.config.screenshot_on_error or not self.vision:
            return None
        try:
            ss_dir = Path(self.config.screenshot_dir)
            ss_dir.mkdir(parents=True, exist_ok=True)
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = ss_dir / f"error_{name}_{ts}.png"
            img = self.vision.screenshot()
            img.save(str(path))
            logger.info(f"Error screenshot saved: {path}")
            return str(path)
        except Exception as e:
            logger.warning(f"Failed to save error screenshot: {e}")
            return None

    def retry(self, max_attempts: int | None = None,
              delay: float | None = None,
              backoff: float | None = None,
              retry_on: tuple = (RPAActionError,),
              context_name: str = "") -> Callable:
        """Decorator: retry a function on failure with exponential backoff."""
        max_attempts = max_attempts or self.config.max_retries
        delay = delay or self.config.retry_base_delay
        backoff = backoff or self.config.retry_backoff
        name = context_name

        def decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                last_exc = None
                current_delay = delay
                for attempt in range(1, max_attempts + 1):
                    try:
                        return func(*args, **kwargs)
                    except retry_on as e:
                        last_exc = e
                        ctx = name or func.__name__
                        if attempt < max_attempts:
                            logger.warning(
                                f"[{ctx}] Attempt {attempt}/{max_attempts} failed: {e}. "
                                f"Retrying in {current_delay:.1f}s..."
                            )
                            time.sleep(current_delay)
                            current_delay *= backoff
                logger.error(
                    f"[{name or func.__name__}] All {max_attempts} attempts failed."
                )
                raise last_exc or RPAActionError(f"Retries exhausted for {name}")
            return wrapper
        return decorator

    def with_recovery(self, func: Callable, recovery: Callable,
                      context_name: str = "") -> Any:
        """Execute func; on failure, run recovery then re-raise."""
        try:
            return func()
        except Exception as e:
            name = context_name or func.__name__
            logger.warning(f"[{name}] Action failed, running recovery: {e}")
            try:
                recovery()
            except Exception as rec_e:
                logger.error(f"[{name}] Recovery also failed: {rec_e}")
            raise
