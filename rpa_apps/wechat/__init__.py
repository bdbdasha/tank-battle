"""WeChat RPA automation module."""

from .wechat_app import WeChatApp, ArticleInfo
from .workflows import WeChatWorkflows

__all__ = ["WeChatApp", "ArticleInfo", "WeChatWorkflows"]
