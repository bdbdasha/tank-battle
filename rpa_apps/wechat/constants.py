"""WeChat desktop client identifiers and constants."""

# Window identification
WECHAT_WINDOW_CLASS = "WeChatMainWndForPC"
WECHAT_WINDOW_TITLE_CN = "微信"
WECHAT_WINDOW_TITLE_EN = "WeChat"
WECHAT_PROCESS = "WeChat.exe"
WECHAT_PATH_DEFAULT = (
    r"C:\Program Files\Tencent\WeChat\WeChat.exe"
)

# Keyboard shortcuts
SHORTCUT_SEARCH = ('ctrl', 'f')
SHORTCUT_SELECT_ALL = ('ctrl', 'a')
SHORTCUT_COPY = ('ctrl', 'c')
SHORTCUT_PASTE = ('ctrl', 'v')
SHORTCUT_CUT = ('ctrl', 'x')

# Search UI approximate positions (ratio relative to window client area)
SEARCH_BOX_X_RATIO = 0.30
SEARCH_BOX_Y_RATIO = 0.05
SEARCH_BOX_HEIGHT = 30

# Search result area
SEARCH_RESULT_Y_START_RATIO = 0.10
SEARCH_RESULT_Y_END_RATIO = 0.90

# Article view
ARTICLE_OPEN_TIMEOUT = 5.0  # seconds for embedded browser to load

# Reference image filenames (relative to resources/wechat_images/)
IMG_SEARCH_ICON = "search_icon.png"
IMG_OA_TAB = "oa_tab.png"
IMG_OA_INDICATOR = "oa_indicator.png"
IMG_FIRST_ARTICLE = "first_article.png"
IMG_MORE_MENU = "more_menu_btn.png"
IMG_COPY_LINK = "copy_link_btn.png"
IMG_CHAT_TAB = "chat_tab.png"
