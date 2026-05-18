"""RPA Core Engine — application-agnostic automation primitives."""

from .config import RPAConfig
from .logger import get_logger, setup_file_logger
from .window_manager import WindowManager
from .input_simulator import InputSimulator
from .vision import VisionSystem, Box
from .waiter import Waiter
from .error_handler import (
    ErrorHandler,
    RPAActionError,
    WindowNotFoundError,
    ImageNotFoundError,
    TimeoutError,
)

__all__ = [
    "RPAConfig",
    "get_logger",
    "setup_file_logger",
    "WindowManager",
    "InputSimulator",
    "VisionSystem",
    "Box",
    "Waiter",
    "ErrorHandler",
    "RPAActionError",
    "WindowNotFoundError",
    "ImageNotFoundError",
    "TimeoutError",
]
