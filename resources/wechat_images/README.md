# WeChat UI Reference Images

These images are used by the RPA engine for visual element recognition.

## How to capture

Run the calibration tool:

```
python tools/image_capture.py
```

It will guide you through capturing each UI element.

## Required images

| Filename | Description |
|----------|-------------|
| `search_icon.png` | The search icon or search box in WeChat's main window |
| `oa_tab.png` | The "公众号" (Official Accounts) tab that appears in search results |
| `oa_indicator.png` | The badge/icon indicating an Official Account in search results |
| `first_article.png` | The first article entry in an OA's article list |
| `more_menu_btn.png` | The "..." (More options) button in the article view |
| `copy_link_btn.png` | The "复制链接" (Copy Link) option in the popup menu after clicking "..." |

## Tips

- Make sure WeChat is maximized on your primary monitor when capturing
- Select a distinctive, unique part of each element
- After capturing, the tool will test if the image can be found on screen
- If a match fails, try capturing a different portion of the element
