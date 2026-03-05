---
name: jimeng-video-creator
description: 自动化操作即梦（Jimeng）网站生成 AI 视频。支持将提示词填入输入框，设置参数（9:16 比例、Seedance 2.0 模型、15 秒），并可选择上传参考图和参考视频。用于 OpenClaw 等 agent 在生成提示词后调用，触发词为 "jimeng 视频生成"。
---

# 即梦视频生成器 (Jimeng Video Creator)

自动化操作即梦（Jimeng/剪映）网站生成 AI 视频。

## 功能概述

- 自动打开即梦网站并登录（需要预先登录或扫码）
- 填入提示词到输入框
- 自动设置参数：
  - 画面比例：9:16（竖屏）
  - 视频模型：Seedance 2.0
  - 视频时长：15 秒
- 可选上传参考图和参考视频
- 自动点击生成按钮

## 快速开始

### 1. 安装依赖

```bash
cd scripts
pip install -r requirements.txt
playwright install chromium
```

### 2. 首次运行（登录）

```bash
# 自动模式（等待 60 秒后自动保存 cookie）
python3 generate_video.py --login

# 自定义等待时间（例如 30 秒）
python3 generate_video.py --login --auto-wait 30

# 手动模式（按 Enter 继续）
python3 generate_video.py --login --auto-wait 0
```

这将打开浏览器，你需要手动登录即梦账号。登录成功后，脚本会等待指定时间然后自动保存 cookie，后续运行无需重复登录。

### 3. 生成视频（纯提示词）

```bash
python3 generate_video.py \
  --prompt "一只可爱的猫咪在草地上追逐蝴蝶，阳光明媚，画面温馨" \
  --output ./output
```

### 4. 生成视频（带参考图）

```bash
python3 generate_video.py \
  --prompt "保持人物特征，让这个人跳一段街舞" \
  --image /path/to/reference.jpg \
  --output ./output
```

### 5. 生成视频（带参考图和参考视频）

```bash
python3 generate_video.py \
  --prompt "让这只狗狗做出参考视频中的动作" \
  --image /path/to/dog.jpg \
  --video /path/to/action.mp4 \
  --output ./output
```

## API 模式（供其他 Agent 调用）

当作为 skill 被其他 agent 调用时，使用 JSON 模式：

```bash
python3 generate_video.py \
  --json '{"prompt":"一只猫咪在跳舞","image_path":"/path/to/cat.jpg","video_path":"/path/to/ref.mp4","output_dir":"./output"}'
```

JSON 参数说明：
- `prompt` (required): 视频生成提示词
- `image_path` (optional): 参考图片的本地路径
- `video_path` (optional): 参考视频的本地路径
- `output_dir` (optional): 输出目录，默认为 `./output`

## 完整参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `--prompt` / `-p` | string | 是 | 视频生成提示词 |
| `--image` / `-i` | string | 否 | 参考图片路径 |
| `--video` / `-v` | string | 否 | 参考视频路径 |
| `--output` / `-o` | string | 否 | 输出目录，默认 `./output` |
| `--json` / `-j` | string | 否 | JSON 格式的参数（API 模式） |
| `--login` | flag | 否 | 仅登录模式，保存 cookie |
| `--auto-wait` | int | 否 | 登录时自动等待秒数，默认 60 |
| `--headless` | flag | 否 | 无头模式（不显示浏览器窗口） |
| `--timeout` | int | 否 | 等待时间（秒），默认 300 |

## 工作流程

1. **检查登录状态**
   - 读取保存的 cookie
   - 如果未登录，提示用户先运行 `--login`

2. **打开即梦网站**
   - 访问 `https://jimeng.jianying.com/ai-tool/home?type=video`
   - 等待页面加载完成

3. **上传参考素材（如有）**
   - 点击上传图片按钮，选择参考图
   - 点击上传视频按钮，选择参考视频

4. **填入提示词**
   - 定位输入框
   - 填入提示词

5. **设置参数**
   - 选择 9:16 比例
   - 选择 Seedance 2.0 模型
   - 选择 15 秒时长

6. **生成视频**
   - 点击生成按钮
   - 等待生成完成

7. **下载视频**
   - 生成完成后，自动下载视频到指定目录
   - 返回下载的文件路径

## 常见问题

**Q: 登录状态过期怎么办？**
A: 重新运行 `python3 generate_video.py --login` 登录。

**Q: 如何查看浏览器自动化过程？**
A: 默认会显示浏览器窗口。如需无头模式，添加 `--headless` 参数。

**Q: 生成视频需要多长时间？**
A: 通常 1-3 分钟，取决于服务器负载。脚本默认等待 300 秒。

## 注意事项

- 首次使用需要先登录即梦账号
- 确保有足够的生成额度
- 参考图和参考视频必须是本地文件路径
- 脚本会保存 cookie 到 `cookies.json`，请妥善保管

## 技术细节

- 使用 Playwright 进行浏览器自动化
- 支持 Chromium 浏览器
- Cookie 保存在脚本同级目录的 `cookies.json`
- 下载的视频文件以时间戳命名

## 参考

- [Playwright 安装指南](references/playwright_setup.md)
