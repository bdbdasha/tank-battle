"""High-level WeChat automation facade.

Usage:
    app = WeChatApp()
    app.ensure_running_and_focused()
    app.search("深圳发布")
    app.select_oa_tab()
    app.click_result_by_name("深圳发布")
    article = app.get_latest_article()
    print(article.title, article.url)
"""

import time
import re
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path

from rpa_core import (
    RPAConfig, WindowManager, InputSimulator, VisionSystem,
    Waiter, ErrorHandler, get_logger, setup_file_logger,
    RPAActionError, WindowNotFoundError, ImageNotFoundError, TimeoutError,
)
from .constants import (
    WECHAT_WINDOW_CLASS, WECHAT_WINDOW_TITLE_CN,
    WECHAT_WINDOW_TITLE_EN, WECHAT_PROCESS,
)
from .locators import WeChatLocator

logger = get_logger(__name__)

CST = timezone(timedelta(hours=8))


@dataclass
class ArticleInfo:
    title: str
    url: str
    source: str
    fetch_time: str
    snippet: str = ""


class WeChatApp:
    def __init__(self, config: RPAConfig | None = None):
        self.config = config or RPAConfig()
        self.wm = WindowManager(self.config)
        self.input = InputSimulator(self.config)
        self.vision = VisionSystem(self.config)
        self.waiter = Waiter(self.config, self.vision, self.wm)
        self.locator = WeChatLocator(self.vision, self.wm, self.input, self.config)
        self.error_handler = ErrorHandler(self.config, self.vision)
        self._hwnd: int | None = None

    # === Lifecycle ===

    def _get_wechat_hwnd(self) -> int | None:
        """Find the WeChat main window."""
        hwnd = self.wm.find_window(
            title=WECHAT_WINDOW_TITLE_CN,
            class_name=WECHAT_WINDOW_CLASS,
        )
        if not hwnd:
            hwnd = self.wm.find_window(
                title=WECHAT_WINDOW_TITLE_EN,
                class_name=WECHAT_WINDOW_CLASS,
            )
        if not hwnd:
            hwnd = self.wm.find_window(process_name=WECHAT_PROCESS)
        return hwnd

    def ensure_running_and_focused(self, timeout: float = 10.0) -> bool:
        """Ensure WeChat is running and its window is active."""
        logger.info("Looking for WeChat window...")
        hwnd = self.waiter.wait_for_window(
            title=WECHAT_WINDOW_TITLE_CN,
            class_name=WECHAT_WINDOW_CLASS,
            timeout=timeout,
        )
        if not hwnd:
            hwnd = self._get_wechat_hwnd()

        if not hwnd:
            raise WindowNotFoundError(
                "WeChat window not found. Please ensure WeChat is running and logged in.",
                self.error_handler.capture_error_context("wechat_not_found"),
            )

        self._hwnd = hwnd
        logger.info(f"WeChat window found: hwnd={hwnd}, title='{self.wm.get_title(hwnd)}'")

        # Ensure visible and focused
        if self.wm.is_minimized(hwnd):
            self.wm.restore(hwnd)
            time.sleep(0.3)

        if not self.wm.is_foreground(hwnd):
            ok = self.wm.ensure_foreground(hwnd, timeout=3.0)
            if not ok:
                raise RPAActionError(
                    "Failed to bring WeChat window to foreground.",
                    self.error_handler.capture_error_context("wechat_foreground"),
                )

        # Maximize for consistent layout
        self.wm.maximize(hwnd)
        time.sleep(0.3)
        return True

    # === Navigation ===

    def search(self, query: str):
        """Execute a search in WeChat for the given query."""
        if not self._hwnd:
            raise RPAActionError("WeChat window not initialized.")
        logger.info(f"Searching for: '{query}'")
        self.locator.focus_search_and_type(self._hwnd, query)
        logger.info("Search executed, waiting for results...")
        time.sleep(0.8)

    def select_oa_tab(self):
        """Switch to the '公众号' (Official Accounts) tab in search results."""
        logger.info("Selecting '公众号' tab...")
        self.locator.click_oa_tab(self._hwnd)
        time.sleep(0.5)

    def click_result_by_name(self, name: str) -> bool:
        """Click on a search result matching the given name."""
        logger.info(f"Looking for result: '{name}'")
        # Try image-based location first
        point = self.locator.locate_oa_in_results(self._hwnd, name_hint=name)
        if point:
            self.input.double_click(point[0], point[1])
            time.sleep(1.0)
            return True

        # Fallback: use keyboard — press Down a few times then Enter
        logger.info("Image locator failed, trying keyboard navigation...")
        for i in range(8):
            self.input.press('down')
            time.sleep(0.2)
        self.input.press('enter')
        time.sleep(1.0)
        return True

    # === Article Operations ===

    def get_latest_article(self) -> ArticleInfo:
        """Fetch the latest article from the currently open OA page."""
        logger.info("Locating first article...")

        # Click on the first article
        box = self.locator.locate_first_article(self._hwnd)
        if box:
            self.input.double_click(box.center_x, box.center_y)
        else:
            # Fallback: try clicking in the article list area
            rect = self.wm.get_rect(self._hwnd)
            w = rect[2] - rect[0]
            h = rect[3] - rect[1]
            self.input.double_click(rect[0] + int(w * 0.3), rect[1] + int(h * 0.3))

        # Wait for article to load
        logger.info("Waiting for article to load...")
        time.sleep(2.0)

        # Get article URL
        url = self.copy_article_link()
        time.sleep(0.5)

        # Get article title
        title = self.get_article_title()
        time.sleep(0.5)

        # Close article view
        self.close_article_view()
        time.sleep(0.3)

        article = ArticleInfo(
            title=title,
            url=url,
            source="深圳发布",
            fetch_time=datetime.now(CST).isoformat(),
        )
        logger.info(f"Article fetched: {article.title[:50] if article.title else 'N/A'}...")
        return article

    def copy_article_link(self) -> str:
        """Copy the article URL via the '...' menu -> 'Copy Link'."""
        logger.info("Copying article link...")

        # Click the "..." more menu button
        menu_pt = self.locator.locate_more_menu(self._hwnd)
        if menu_pt:
            self.input.click(menu_pt[0], menu_pt[1])
            time.sleep(0.5)
        else:
            # Fallback: top-right corner
            rect = self.wm.get_rect(self._hwnd)
            self.input.click(rect[2] - 60, rect[1] + 40)
            time.sleep(0.5)

        # Click "复制链接" (Copy Link) in the popup menu
        link_pt = self.locator.locate_copy_link(self._hwnd)
        if link_pt:
            self.input.click(link_pt[0], link_pt[1])
        else:
            # Fallback: click in the menu area
            rect = self.wm.get_rect(self._hwnd)
            self.input.click(rect[2] - 100, rect[1] + 120)

        time.sleep(0.4)

        # Read from clipboard
        url = self.input.get_clipboard()
        # Basic URL validation
        if url and ('http' in url or 'mp.weixin' in url or 'weixin' in url):
            logger.info(f"URL copied: {url[:80]}...")
            return url.strip()

        # Fallback: try Ctrl+A then Ctrl+C in the article to get the URL from page content
        logger.warning("Clipboard doesn't contain a URL, trying alternative...")
        self.input.select_all()
        time.sleep(0.2)
        self.input.copy()
        time.sleep(0.3)
        content = self.input.get_clipboard()
        # Try to find a URL in the copied content
        urls = re.findall(r'https?://[^\s"\']+', content)
        if urls:
            return urls[0].strip()

        return url.strip() if url else ""

    def get_article_title(self) -> str:
        """Extract the article title."""
        logger.info("Getting article title...")

        # Attempt 1: Read from window title bar
        if self._hwnd:
            title = self.wm.get_title(self._hwnd)
            # Window title may contain article title
            if title and title not in (WECHAT_WINDOW_TITLE_CN, WECHAT_WINDOW_TITLE_EN, ""):
                logger.info(f"Title from window: {title[:50]}...")
                return title.strip()

        # Attempt 2: Select all content, copy, and extract first meaningful line
        self.input.select_all()
        time.sleep(0.2)
        self.input.copy()
        time.sleep(0.3)
        content = self.input.get_clipboard()

        if content:
            lines = [l.strip() for l in content.split('\n') if l.strip()]
            # First non-empty, non-URL line is likely the title
            for line in lines[:5]:
                if len(line) > 5 and not line.startswith('http'):
                    logger.info(f"Title from content: {line[:50]}...")
                    return line.strip()

        return content.split('\n')[0].strip() if content else ""

    def close_article_view(self):
        """Close the embedded article browser."""
        logger.info("Closing article view...")
        self.input.hotkey('alt', 'f4')
        time.sleep(0.5)
