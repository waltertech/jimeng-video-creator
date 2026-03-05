# Playwright 安装指南

## 系统要求

- Python 3.8 或更高版本
- macOS、Linux 或 Windows

## 安装步骤

### 1. 安装 Python 包

```bash
pip install playwright>=1.40.0
```

或使用 requirements.txt:

```bash
pip install -r requirements.txt
```

### 2. 安装浏览器

```bash
playwright install chromium
```

或安装所有浏览器:

```bash
playwright install
```

## 常见问题

### macOS 权限问题

如果遇到权限错误，尝试:

```bash
# 使用 --with-deps 安装系统依赖
playwright install --with-deps chromium
```

### 找不到 Playwright 命令

确保 pip 安装的包在 PATH 中:

```bash
# 检查安装位置
pip show playwright

# 或使用 Python 模块方式运行
python -m playwright install chromium
```

### 浏览器启动失败

1. 确保系统依赖完整:
   ```bash
   # macOS
   brew install --cask chromium
   ```

2. 检查是否有杀毒软件阻止浏览器启动

3. 尝试指定浏览器可执行文件路径（高级）

## 验证安装

创建一个测试脚本:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("https://example.com")
    print(page.title())
    browser.close()
```

运行测试:

```bash
python test_playwright.py
```

## 更新 Playwright

```bash
pip install --upgrade playwright
playwright install chromium
```

## 参考链接

- [Playwright 官方文档](https://playwright.dev/python/)
- [API 参考](https://playwright.dev/python/docs/api/class-playwright)
