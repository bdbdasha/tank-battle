from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RPAConfig:
    # Timeouts (seconds)
    default_timeout: float = 10.0
    long_timeout: float = 30.0
    short_timeout: float = 3.0

    # Image recognition
    confidence_threshold: float = 0.85
    grayscale: bool = True

    # Human-like behavior
    mouse_move_duration: tuple[float, float] = (0.1, 0.4)
    type_interval: tuple[float, float] = (0.03, 0.08)
    click_duration: tuple[float, float] = (0.05, 0.15)
    random_delay: tuple[float, float] = (0.1, 0.5)

    # Retry
    max_retries: int = 3
    retry_base_delay: float = 1.0
    retry_backoff: float = 2.0

    # Screenshot
    screenshot_on_error: bool = True
    screenshot_dir: str = "./error_screenshots"

    # Resource paths
    resources_dir: str = "./resources"
    output_dir: str = "./output"
