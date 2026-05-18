"""Multi-strategy UI element locators for WeChat.

Each locator tries strategies in priority order:
  1. Image recognition (if reference image exists)
  2. Keyboard navigation (shortcuts)
  3. Relative positioning (ratio of window dimensions)
  4. Absolute coordinates (last resort)
"""

from enum import Enum
from pathlib import Path

from rpa_core import (
    VisionSystem, WindowManager, InputSimulator, Box, get_logger, RPAConfig,
)
from . import constants as C

logger = get_logger(__name__)


class LocatorStrategy(Enum):
    IMAGE = "image"
    KEYBOARD = "keyboard"
    RELATIVE = "relative"
    ABSOLUTE = "absolute"


class WeChatLocator:
    def __init__(self, vision: VisionSystem, wm: WindowManager,
                 input_sim: InputSimulator, config: RPAConfig | None = None):
        self.vision = vision
        self.wm = wm
        self.input = input_sim
        self.config = config or RPAConfig()
        self._img_dir = Path(self.config.resources_dir) / "wechat_images"

    def _img_path(self, name: str) -> str:
        return str(self._img_dir / name)

    def _get_window_rect(self, hwnd: int) -> tuple[int, int, int, int] | None:
        try:
            return self.wm.get_rect(hwnd)
        except Exception:
            return None

    # --- Search Box ---

    def locate_search_box(self, hwnd: int) -> tuple[int, int] | None:
        """Find the search box center. Uses Ctrl+F shortcut as primary."""
        # Strategy 1: Keyboard — Ctrl+F focuses the search box
        self.input.hotkey(*C.SHORTCUT_SEARCH)
        import time
        time.sleep(0.5)
        # After Ctrl+F, the cursor is in the search box.
        # Return current mouse position as fallback indicator
        rect = self._get_window_rect(hwnd)
        if rect:
            return (rect[0] + int((rect[2] - rect[0]) * C.SEARCH_BOX_X_RATIO),
                    rect[1] + int((rect[3] - rect[1]) * C.SEARCH_BOX_Y_RATIO))
        return None

    def focus_search_and_type(self, hwnd: int, query: str):
        """Focus search box and type/paste the query."""
        # Use Ctrl+F to focus search
        self.input.hotkey(*C.SHORTCUT_SEARCH)
        import time
        time.sleep(0.4)
        # Select any existing text
        self.input.select_all()
        time.sleep(0.1)
        # Paste Chinese query (more reliable than typing)
        self.input.type_chinese(query)
        time.sleep(0.6)  # Wait for search debounce

    # --- OA Tab ---

    def locate_oa_tab(self, hwnd: int) -> tuple[int, int] | None:
        """Find the '公众号' (Official Account) tab in search results."""
        # Strategy 1: Image recognition
        img_path = self._img_path(C.IMG_OA_TAB)
        if Path(img_path).exists():
            point = self.vision.find(img_path)
            if point:
                return point

        # Strategy 2: Relative position — OA tab is typically below search results header
        rect = self._get_window_rect(hwnd)
        if rect:
            w = rect[2] - rect[0]
            h = rect[3] - rect[1]
            return (rect[0] + int(w * 0.25), rect[1] + int(h * 0.12))
        return None

    def click_oa_tab(self, hwnd: int) -> bool:
        """Click the '公众号' tab. Falls back to keyboard Tab navigation."""
        point = self.locate_oa_tab(hwnd)
        if point:
            self.input.click(point[0], point[1])
            import time
            time.sleep(0.5)
            return True
        # Fallback: Try pressing Tab several times and Enter
        import time
        for _ in range(5):
            self.input.press('tab')
            time.sleep(0.15)
        self.input.press('enter')
        time.sleep(0.5)
        return True

    # --- Official Account in Results ---

    def locate_oa_in_results(self, hwnd: int,
                             name_hint: str = "") -> tuple[int, int] | None:
        """Find the target official account entry in search results."""
        # Strategy 1: Image recognition for OA indicator badge
        img_path = self._img_path(C.IMG_OA_INDICATOR)
        if Path(img_path).exists():
            point = self.vision.find(img_path)
            if point:
                return point

        # Strategy 2: Relative — first OA result appears below the OA tab
        rect = self._get_window_rect(hwnd)
        if rect:
            w = rect[2] - rect[0]
            h = rect[3] - rect[1]
            return (rect[0] + int(w * 0.25), rect[1] + int(h * 0.20))
        return None

    # --- First Article ---

    def locate_first_article(self, hwnd: int) -> Box | None:
        """Find the first/latest article entry in the OA's article list."""
        img_path = self._img_path(C.IMG_FIRST_ARTICLE)
        if Path(img_path).exists():
            return self.vision.locate(img_path)

        rect = self._get_window_rect(hwnd)
        if rect:
            w = rect[2] - rect[0]
            h = rect[3] - rect[1]
            return Box(
                rect[0] + int(w * 0.05), rect[1] + int(h * 0.25),
                int(w * 0.55), 80,
            )
        return None

    # --- Article View: More Menu ---

    def locate_more_menu(self, hwnd: int) -> tuple[int, int] | None:
        """Find the '...' (more options) button in article view."""
        img_path = self._img_path(C.IMG_MORE_MENU)
        if Path(img_path).exists():
            point = self.vision.find(img_path)
            if point:
                return point

        # Relative: top-right corner of the window
        rect = self._get_window_rect(hwnd)
        if rect:
            return (rect[2] - 60, rect[1] + 40)
        return None

    # --- Article View: Copy Link ---

    def locate_copy_link(self, hwnd: int) -> tuple[int, int] | None:
        """Find the '复制链接' (Copy Link) button in the popup menu."""
        img_path = self._img_path(C.IMG_COPY_LINK)
        if Path(img_path).exists():
            point = self.vision.find(img_path)
            if point:
                return point

        # Relative: after clicking "...", the menu appears near it
        rect = self._get_window_rect(hwnd)
        if rect:
            return (rect[2] - 100, rect[1] + 120)
        return None
