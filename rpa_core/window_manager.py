"""Window management using win32gui and pygetwindow."""

import time
import ctypes
from ctypes import wintypes
from pathlib import Path

import win32gui
import win32con
import win32process
import pygetwindow as gw

from .config import RPAConfig
from .logger import get_logger

logger = get_logger(__name__)


class WindowManager:
    def __init__(self, config: RPAConfig | None = None):
        self.config = config or RPAConfig()

    # --- Find ---

    def find_window(self, title: str | None = None,
                    class_name: str | None = None,
                    process_name: str | None = None) -> int | None:
        """Find a window by title, class name, or process name. Returns hwnd or None."""
        if process_name:
            hwnd = self._find_by_process(process_name)
            if hwnd:
                return hwnd

        if class_name and title:
            hwnd = win32gui.FindWindow(class_name, title)
            return hwnd if hwnd else None

        matches = self.find_windows(title=title, class_name=class_name)
        return matches[0] if matches else None

    def find_windows(self, title: str | None = None,
                     class_name: str | None = None) -> list[int]:
        """Find all windows matching criteria."""
        results: list[int] = []
        title_lower = title.lower() if title else None

        def _enum(hwnd: int, _ctx):
            if not win32gui.IsWindowVisible(hwnd):
                return True
            w_title = win32gui.GetWindowText(hwnd)
            w_class = win32gui.GetClassName(hwnd)
            if class_name and w_class != class_name:
                return True
            if title_lower and title_lower not in w_title.lower():
                return True
            results.append(hwnd)
            return True

        win32gui.EnumWindows(_enum, None)
        return results

    def _find_by_process(self, process_name: str) -> int | None:
        """Find the main window of a process by .exe name."""
        name_lower = process_name.lower()

        def _enum(hwnd: int, _ctx):
            if not win32gui.IsWindowVisible(hwnd):
                return True
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                handle = win32api.OpenProcess(
                    win32con.PROCESS_QUERY_INFORMATION | win32con.PROCESS_VMREAD,
                    False, pid
                )
                exe_path = win32process.GetModuleFileNameEx(handle, 0)
                handle.close()
                if Path(exe_path).name.lower() == name_lower:
                    _ctx.append(hwnd)
            except Exception:
                pass
            return True

        import win32api
        results: list[int] = []
        win32gui.EnumWindows(_enum, results)
        return results[0] if results else None

    # --- Activate ---

    def activate(self, hwnd: int) -> bool:
        """Bring window to foreground."""
        try:
            if self.is_minimized(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                time.sleep(0.3)

            # Attach foreground input — use the Alt key trick
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)  # Alt down
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)  # Alt up
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.2)
            return self.is_foreground(hwnd)
        except Exception as e:
            logger.warning(f"Failed to activate window {hwnd}: {e}")
            return False

    def ensure_foreground(self, hwnd: int, timeout: float | None = None) -> bool:
        """Bring window to foreground with retries."""
        timeout = timeout or self.config.short_timeout
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.activate(hwnd):
                return True
            time.sleep(0.5)
        return False

    # --- Window state ---

    def maximize(self, hwnd: int) -> bool:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            return True
        except Exception:
            return False

    def restore(self, hwnd: int) -> bool:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            return True
        except Exception:
            return False

    def minimize(self, hwnd: int) -> bool:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            return True
        except Exception:
            return False

    def close(self, hwnd: int) -> bool:
        try:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            return True
        except Exception:
            return False

    # --- Query ---

    def get_rect(self, hwnd: int) -> tuple[int, int, int, int]:
        """Return (left, top, right, bottom) in screen coordinates."""
        return win32gui.GetWindowRect(hwnd)

    def get_client_rect(self, hwnd: int) -> tuple[int, int, int, int]:
        """Return client area (0, 0, width, height)."""
        return win32gui.GetClientRect(hwnd)

    def client_to_screen(self, hwnd: int, x: int, y: int) -> tuple[int, int]:
        """Convert client coordinates to screen coordinates."""
        pt = win32gui.ClientToScreen(hwnd, (int(x), int(y)))
        return (pt[0], pt[1])

    def get_title(self, hwnd: int) -> str:
        return win32gui.GetWindowText(hwnd)

    def get_class_name(self, hwnd: int) -> str:
        return win32gui.GetClassName(hwnd)

    def is_visible(self, hwnd: int) -> bool:
        return bool(win32gui.IsWindowVisible(hwnd))

    def is_minimized(self, hwnd: int) -> bool:
        return bool(win32gui.IsIconic(hwnd))

    def is_foreground(self, hwnd: int) -> bool:
        return win32gui.GetForegroundWindow() == hwnd

    def enum_child_windows(self, hwnd: int) -> list[int]:
        """List all child window handles."""
        children: list[int] = []

        def _enum(child_hwnd, ctx):
            ctx.append(child_hwnd)
            return True

        win32gui.EnumChildWindows(hwnd, _enum, children)
        return children

    # --- Move / resize ---

    def move_resize(self, hwnd: int, left: int, top: int,
                    width: int, height: int) -> bool:
        try:
            win32gui.MoveWindow(hwnd, left, top, width, height, True)
            return True
        except Exception:
            return False

    def get_window_at_point(self, x: int, y: int) -> int | None:
        hwnd = win32gui.WindowFromPoint((x, y))
        return hwnd if hwnd else None
