#!/usr/bin/env python3
"""
Task: Fetch latest article from 深圳发布 (Shenzhen Release)
Target: WeChat Desktop Client

This script automates WeChat to:
1. Search for "深圳发布" Official Account
2. Open the Official Account page
3. Open the latest article
4. Copy the article title and URL
5. Save the title and URL to a local document

Usage:
    python tasks/shenzhen_release.py

Prerequisites:
    - WeChat desktop must be installed, running, and logged in
    - Run tools/image_capture.py first to capture reference images
"""

import sys
import time
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rpa_core import (
    RPAConfig, get_logger, setup_file_logger,
    RPAActionError, WindowNotFoundError,
)
from rpa_apps.wechat import WeChatApp, WeChatWorkflows

logger = get_logger(__name__)


def main():
    # Setup file logging
    setup_file_logger("./logs")

    # Configure with generous timeouts (WeChat can be slow)
    config = RPAConfig(
        default_timeout=15.0,
        long_timeout=45.0,
        short_timeout=5.0,
        confidence_threshold=0.85,
        screenshot_on_error=True,
        screenshot_dir="./error_screenshots",
    )

    app = WeChatApp(config)

    try:
        # Step 1: Ensure WeChat is running and focused
        print("\n" + "=" * 50)
        print("  深圳发布 Article Fetcher")
        print("=" * 50 + "\n")
        print("Looking for WeChat window...")
        print("(Make sure WeChat is running and logged in)\n")

        app.ensure_running_and_focused(timeout=15.0)
        print("WeChat window found and activated.\n")

        # Give user time to see what's happening
        time.sleep(0.5)

        # Step 2-7: Execute the full workflow
        article = WeChatWorkflows.fetch_latest_oa_article(
            app, oa_name="深圳发布"
        )

        # Step 8: Save to file
        output_path = WeChatWorkflows.save_article(article, output_dir="./output")

        # Print results
        print("\n" + "=" * 50)
        print("  Success!")
        print("=" * 50)
        print(f"  Title : {article.title}")
        print(f"  URL   : {article.url}")
        print(f"  Time  : {article.fetch_time}")
        print(f"  Saved : {output_path}")
        print("=" * 50 + "\n")

    except WindowNotFoundError as e:
        print(f"\n[ERROR] {e}")
        print("\nPlease make sure:")
        print("  1. WeChat (微信) is installed")
        print("  2. WeChat is currently running")
        print("  3. You are logged into your account")
        print("  4. The main chat window is visible on screen")
        sys.exit(1)

    except RPAActionError as e:
        print(f"\n[ERROR] {e}")
        if e.screenshot_path:
            print(f"  Error screenshot: {e.screenshot_path}")
        print("\nTroubleshooting tips:")
        print("  1. Run 'python tools/image_capture.py' to re-capture reference images")
        print("  2. Make sure WeChat window is maximized on your primary screen")
        print("  3. Check that WeChat's UI language is Chinese (中文)")
        print("  4. Try running the search manually first to verify it works")
        sys.exit(1)

    except Exception as e:
        print(f"\n[UNEXPECTED ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
