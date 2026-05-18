"""High-level, composable WeChat automation workflows."""

import json
from pathlib import Path

from rpa_core import get_logger, RPAActionError
from .wechat_app import WeChatApp, ArticleInfo

logger = get_logger(__name__)


class WeChatWorkflows:
    """Reusable WeChat automation workflows."""

    @staticmethod
    def fetch_latest_oa_article(app: WeChatApp, oa_name: str) -> ArticleInfo:
        """Complete workflow to fetch the latest article from an official account.

        Steps:
        1. Search for the OA by name
        2. Switch to OA tab in results
        3. Click on the OA to see its articles
        4. Open the latest article
        5. Copy title and link
        6. Close article view

        Returns ArticleInfo or raises RPAActionError.
        """
        logger.info(f"=== Fetching latest article from '{oa_name}' ===")

        # Step 1: Search
        app.search(oa_name)

        # Step 2: Select OA tab
        app.select_oa_tab()

        # Step 3: Click on the official account
        app.click_result_by_name(oa_name)

        # Step 4-6: Open and extract latest article
        article = app.get_latest_article()

        if not article.url:
            raise RPAActionError(
                f"Failed to extract article URL for '{oa_name}'."
            )

        logger.info(f"=== Article fetched successfully ===")
        logger.info(f"  Title: {article.title[:60] if article.title else 'Unknown'}...")
        logger.info(f"  URL: {article.url[:80]}...")
        logger.info(f"  Time: {article.fetch_time}")

        return article

    @staticmethod
    def save_article(article: ArticleInfo,
                     output_dir: str = "./output") -> Path:
        """Save article info to a JSONL file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Save as JSONL (append, one JSON object per line)
        jsonl_file = output_path / "articles.jsonl"
        record = {
            "title": article.title,
            "url": article.url,
            "source": article.source,
            "fetch_time": article.fetch_time,
            "snippet": article.snippet,
        }

        with open(jsonl_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

        # Also save as readable text
        txt_file = output_path / "articles.txt"
        with open(txt_file, 'a', encoding='utf-8') as f:
            f.write(f"[{article.fetch_time}] {article.source}\n")
            f.write(f"Title: {article.title}\n")
            f.write(f"URL: {article.url}\n")
            f.write(f"{'-' * 60}\n\n")

        logger.info(f"Article saved to: {jsonl_file} and {txt_file}")
        return jsonl_file
