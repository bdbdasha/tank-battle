# 坦克大战 + 微信RPA工具

## 1. 坦克大战 (Tank Battle)

经典坦克大战网页游戏，纯 HTML/CSS/JS 实现。

**运行**: 在浏览器中打开 `tank-battle.html`

**操作**:
- WASD / 方向键 移动
- 空格键 射击
- 支持移动端触屏

**特性**: 3种关卡、AI敌方坦克、可破坏砖墙/不可破坏钢墙、音效、分数系统

---

## 2. 微信 RPA 自动化工具

类似"影刀"的 Python RPA 工具，能模拟鼠标键盘操作电脑上的微信客户端。

**项目结构**:
```
rpa_core/          # 核心引擎（应用无关，可复用）
  ├── config.py         # 全局配置
  ├── window_manager.py # 窗口查找/激活
  ├── input_simulator.py # 拟人化鼠标/键盘
  ├── vision.py         # 图像识别 (OpenCV) + OCR
  ├── waiter.py         # 智能轮询等待
  ├── error_handler.py  # 重试+错误截图
  └── logger.py         # 结构化日志
rpa_apps/wechat/   # 微信专用模块
  ├── constants.py      # 窗口类名、快捷键
  ├── locators.py       # 多策略UI定位器
  ├── wechat_app.py     # 微信自动化外观类
  └── workflows.py      # 高层工作流
tasks/             # 任务脚本
  └── shenzhen_release.py  # 搜索深圳发布公众号最新文章
tools/             # 辅助工具
  └── image_capture.py # 参考图像捕获校准工具
```

### 安装

```bash
pip install -r requirements.txt
```

### 使用方法

**步骤 1: 校准图像（仅首次）**

确保微信已登录并显示主窗口，运行:
```bash
python tools/image_capture.py
```
按提示截取微信 UI 元素（搜索框、公众号标签等）。

**步骤 2: 运行任务**

```bash
python tasks/shenzhen_release.py
```

该脚本会:
1. 激活微信窗口
2. 搜索"深圳发布"公众号
3. 点开最新文章
4. 复制标题和链接
5. 存入 `output/articles.jsonl` 和 `output/articles.txt`

### 核心引擎测试

用记事本验证核心引擎:
```bash
python test_core.py
```

### 依赖

- Python 3.10+
- opencv-python (图像识别)
- PyAutoGUI (输入模拟)
- pywin32 (Windows API)
- pyperclip (剪贴板)
