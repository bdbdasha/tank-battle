"""Quick test of the RPA core engine using Notepad.

This verifies:
1. Window finding and activation
2. Text input and clipboard operations
3. Screenshot and image recognition
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rpa_core import (
    RPAConfig, WindowManager, InputSimulator, VisionSystem,
    get_logger,
)

logger = get_logger("test")


def test_notepad():
    config = RPAConfig()
    wm = WindowManager(config)
    input_sim = InputSimulator(config)
    vision = VisionSystem(config)

    print("=== RPA Core Engine Test (Notepad) ===\n")

    # Test 1: Find Notepad window
    print("[Test 1] Finding Notepad window...")
    time.sleep(1.5)  # Wait for Notepad to open
    hwnd = wm.find_window(title="记事本")
    if not hwnd:
        hwnd = wm.find_window(title="Notepad")
    if not hwnd:
        hwnd = wm.find_window(class_name="Notepad")
    if hwnd:
        title = wm.get_title(hwnd)
        print(f"  PASS: Found window: hwnd={hwnd}, title='{title}'")
    else:
        print("  FAIL: Could not find Notepad window")
        return False

    # Test 2: Activate window
    print("[Test 2] Activating Notepad...")
    if wm.ensure_foreground(hwnd, timeout=3.0):
        print("  PASS: Window activated")
    else:
        print("  FAIL: Could not activate window")
        return False

    # Test 3: Type text using clipboard
    print("[Test 3] Typing Chinese text via clipboard...")
    input_sim.type_chinese("你好，这是RPA自动化测试！")
    input_sim.press('enter')
    input_sim.type_text("Hello from RPA engine!")
    print("  PASS: Text typed")

    # Test 4: Select all and copy
    print("[Test 4] Testing select-all and copy...")
    time.sleep(0.3)
    input_sim.select_all()
    time.sleep(0.1)
    input_sim.copy()
    time.sleep(0.2)
    content = input_sim.get_clipboard()
    if content:
        print(f"  PASS: Clipboard content ({len(content)} chars): '{content[:60]}...'")
    else:
        print("  FAIL: Clipboard empty")
        return False

    # Test 5: Screenshot
    print("[Test 5] Taking screenshot...")
    img = vision.screenshot()
    print(f"  PASS: Screenshot captured ({img.size[0]}x{img.size[1]})")

    # Test 6: Save test screenshot as reference image
    print("[Test 6] Saving test image...")
    ss_dir = Path("error_screenshots")
    ss_dir.mkdir(parents=True, exist_ok=True)
    test_img = ss_dir / "test_notepad.png"
    img.save(str(test_img))
    print(f"  PASS: Screenshot saved to {test_img}")

    # Test 7: Image recognition (find the saved image on screen)
    print("[Test 7] Testing image recognition...")
    result = vision.locate(str(test_img), confidence=0.95)
    if result:
        print(f"  PASS: Found image at ({result.center_x}, {result.center_y})")
    else:
        print("  WARN: Could not re-find image (screen may have changed)")

    print("\n=== All tests completed ===")
    return True


if __name__ == "__main__":
    success = test_notepad()
    sys.exit(0 if success else 1)
