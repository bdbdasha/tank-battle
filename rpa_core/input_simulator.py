"""Human-like mouse and keyboard input simulation."""

import time
import random
import pyautogui
import pyperclip

from .config import RPAConfig
from .logger import get_logger

logger = get_logger(__name__)

# Prevent pyautogui failsafe from blocking RPA on corner moves
pyautogui.FAILSAFE = False


class InputSimulator:
    def __init__(self, config: RPAConfig | None = None):
        self.config = config or RPAConfig()

    def _rand(self, rng: tuple[float, float]) -> float:
        return random.uniform(*rng)

    def _pause(self):
        time.sleep(self._rand(self.config.random_delay))

    # --- Mouse ---

    def move_to(self, x: int, y: int, duration: float | None = None,
                human_like: bool = True):
        if duration is None:
            duration = self._rand(self.config.mouse_move_duration)

        if human_like:
            pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeOutQuad)
            # Small random offset to mimic human imprecision
            jitter_x = x + random.randint(-2, 2)
            jitter_y = y + random.randint(-2, 2)
            pyautogui.moveTo(jitter_x, jitter_y, duration=0.02)
        else:
            pyautogui.moveTo(x, y, duration=duration)

    def click(self, x: int, y: int, button: str = 'left',
              clicks: int = 1, human_like: bool = True):
        if human_like:
            self.move_to(x, y, human_like=True)

        if button == 'right':
            pyautogui.rightClick(x, y)
        elif button == 'middle':
            pyautogui.middleClick(x, y)
        else:
            pyautogui.click(x, y, clicks=clicks)
        self._pause()

    def double_click(self, x: int, y: int):
        self.click(x, y, clicks=2)

    def right_click(self, x: int, y: int):
        self.click(x, y, button='right')

    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5):
        self.move_to(x1, y1)
        pyautogui.drag(x2 - x1, y2 - y1, duration=duration)
        self._pause()

    def scroll(self, clicks: int, x: int | None = None, y: int | None = None):
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x, y)
        else:
            pyautogui.scroll(clicks)
        self._pause()

    # --- Keyboard ---

    def type_text(self, text: str, interval: float | None = None,
                  human_like: bool = True):
        if human_like:
            interval = interval or self._rand(self.config.type_interval)
        else:
            interval = interval or 0.02
        pyautogui.typewrite(text, interval=interval)
        self._pause()

    def press(self, key: str):
        pyautogui.press(key)
        self._pause()

    def key_down(self, key: str):
        pyautogui.keyDown(key)

    def key_up(self, key: str):
        pyautogui.keyUp(key)

    def hotkey(self, *keys: str):
        pyautogui.hotkey(*keys)
        self._pause()

    # --- Clipboard ---

    def copy(self):
        self.hotkey('ctrl', 'c')

    def paste(self):
        self.hotkey('ctrl', 'v')

    def select_all(self):
        self.hotkey('ctrl', 'a')

    def get_clipboard(self) -> str:
        try:
            return pyperclip.paste() or ""
        except Exception:
            return ""

    def set_clipboard(self, text: str):
        pyperclip.copy(text)
        time.sleep(0.1)

    def type_chinese(self, text: str):
        """Type Chinese text via clipboard paste (only reliable method)."""
        self.set_clipboard(text)
        self.paste()
        time.sleep(0.3)
