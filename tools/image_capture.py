#!/usr/bin/env python3
"""Interactive tool to capture reference images for RPA image recognition.

Usage:
    python tools/image_capture.py

This tool helps you capture screenshots of UI elements (like WeChat's search
icon, OA tab, etc.) that the RPA engine will use for image-based location.

Instructions:
1. Run this script
2. Position the target UI element on screen
3. Press Enter to take a full screenshot
4. Click and drag to select the region containing the element
5. Enter a name for the element
6. The cropped image is saved to resources/wechat_images/
"""

import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def capture_region():
    """Use a simple tkinter overlay to capture a screen region."""
    import tkinter as tk
    from PIL import ImageGrab

    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.attributes('-alpha', 0.3)
    root.attributes('-topmost', True)
    root.configure(bg='black')

    canvas = tk.Canvas(root, bg='black', highlightthickness=0)
    canvas.pack(fill='both', expand=True)

    rect_data = {'start_x': None, 'start_y': None, 'end_x': None, 'end_y': None}
    rect_id = [None]

    def on_mouse_down(event):
        rect_data['start_x'] = event.x
        rect_data['start_y'] = event.y

    def on_mouse_move(event):
        if rect_data['start_x'] is not None:
            if rect_id[0]:
                canvas.delete(rect_id[0])
            rect_id[0] = canvas.create_rectangle(
                rect_data['start_x'], rect_data['start_y'],
                event.x, event.y,
                outline='red', width=2,
            )

    def on_mouse_up(event):
        rect_data['end_x'] = event.x
        rect_data['end_y'] = event.y
        root.quit()

    def on_key(event):
        if event.keysym == 'Escape':
            rect_data['start_x'] = None  # signal cancel
            root.quit()

    canvas.bind('<Button-1>', on_mouse_down)
    canvas.bind('<B1-Motion>', on_mouse_move)
    canvas.bind('<ButtonRelease-1>', on_mouse_up)
    root.bind('<Escape>', on_key)

    print("Click and drag to select the UI element region. Press Esc to cancel.")
    root.mainloop()
    root.destroy()

    if rect_data['start_x'] is None:
        return None

    x1 = min(rect_data['start_x'], rect_data['end_x'])
    y1 = min(rect_data['start_y'], rect_data['end_y'])
    x2 = max(rect_data['start_x'], rect_data['end_x'])
    y2 = max(rect_data['start_y'], rect_data['end_y'])

    if x2 - x1 < 5 or y2 - y1 < 5:
        print("Selection too small. Please try again.")
        return None

    img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
    return img


def test_match(image_path: str):
    """Test if the captured image can be reliably found on screen."""
    from rpa_core.vision import VisionSystem
    vs = VisionSystem()
    print(f"Testing image recognition for: {image_path}")
    result = vs.locate(image_path, confidence=0.85)
    if result:
        print(f"  Match found at: ({result.center_x}, {result.center_y})")
        return True
    else:
        print("  WARNING: Could not find the image on screen.")
        print("  You may need to re-capture or adjust the region.")
        return False


def main():
    output_dir = Path(__file__).resolve().parent.parent / "resources" / "wechat_images"
    output_dir.mkdir(parents=True, exist_ok=True)

    elements = [
        ("search_icon", "Search icon / search box"),
        ("oa_tab", "'公众号' (Official Accounts) tab in search results"),
        ("oa_indicator", "Official Account indicator badge in search results"),
        ("first_article", "First article entry in the OA article list"),
        ("more_menu_btn", "'...' (More options) button in article view"),
        ("copy_link_btn", "'复制链接' (Copy Link) option in the popup menu"),
    ]

    print("=" * 60)
    print("  WeChat RPA — Image Capture Calibration Tool")
    print("=" * 60)
    print()
    print("For each UI element:")
    print("  1. Make sure WeChat is showing the element on screen")
    print("  2. Click and drag to select the element")
    print("  3. The captured image will be saved and tested")
    print()
    print("Elements to capture:")
    for name, desc in elements:
        exists = "✓" if (output_dir / f"{name}.png").exists() else "○"
        print(f"  {exists}  {name} - {desc}")
    print()

    input("Press Enter when ready to begin...")

    for name, desc in elements:
        print(f"\n--- Capture: {name} ---")
        print(f"Description: {desc}")
        input("Press Enter to capture...")

        img = capture_region()
        if img is None:
            print("  Skipped.")
            continue

        save_path = output_dir / f"{name}.png"
        img.save(str(save_path))
        print(f"  Saved to: {save_path}")

        test_match(str(save_path))

    print(f"\nAll captures saved to: {output_dir}")
    print("You can now run the main task: python tasks/shenzhen_release.py")


if __name__ == "__main__":
    main()
