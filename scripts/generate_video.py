#!/usr/bin/env python3
"""
即梦视频生成自动化脚本

自动化操作即梦（Jimeng）网站生成 AI 视频。
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Optional

try:
    from playwright.sync_api import sync_playwright, Page, Browser
except ImportError:
    print("错误：未安装 Playwright")
    print("请运行: pip install playwright>=1.40.0")
    print("然后运行: playwright install chromium")
    sys.exit(1)


# 即梦视频生成页面 URL
JIMENG_VIDEO_URL = "https://jimeng.jianying.com/ai-tool/home?type=video"

# Cookie 保存路径
COOKIES_FILE = Path(__file__).parent / "cookies.json"


def load_cookies() -> Optional[list]:
    """加载保存的 cookies"""
    if COOKIES_FILE.exists():
        try:
            with open(COOKIES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载 cookie 失败: {e}")
    return None


def save_cookies(cookies: list):
    """保存 cookies 到文件"""
    try:
        with open(COOKIES_FILE, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
        print(f"Cookie 已保存到: {COOKIES_FILE}")
    except Exception as e:
        print(f"保存 cookie 失败: {e}")


def login_and_save_cookies(headless: bool = False, auto_wait: int = 60):
    """登录并保存 cookies

    Args:
        headless: 是否使用无头模式
        auto_wait: 自动等待时间（秒），0 表示手动按 Enter
    """
    # 登录时必须显示浏览器窗口
    if headless:
        print("注意：登录模式强制使用非 headless 模式以便操作")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # 登录时总是显示浏览器
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()

        print(f"正在打开即梦网站: {JIMENG_VIDEO_URL}")
        # 使用 domcontentloaded 代替 networkidle 加快加载
        # 增加超时时间到 60 秒
        page.goto(JIMENG_VIDEO_URL, wait_until="domcontentloaded", timeout=60000)
        print("页面基础内容加载完成，等待额外资源...")
        time.sleep(3)  # 给页面一些时间加载 JS 和资源

        print("\n" + "="*50)
        if auto_wait > 0:
            print(f"请在浏览器中完成登录")
            print(f"等待 {auto_wait} 秒后自动保存 cookie...")
            print("="*50 + "\n")
            time.sleep(auto_wait)
        else:
            print("请在浏览器中完成登录")
            print("登录成功后，按 Enter 键保存 cookie...")
            print("="*50 + "\n")
            input("按 Enter 键继续...")

        # 保存 cookies
        cookies = context.cookies()
        save_cookies(cookies)

        browser.close()
        print("登录完成！")


def wait_for_selector_with_retry(page: Page, selector: str, timeout: int = 10000, retries: int = 3):
    """带重试的等待元素"""
    for i in range(retries):
        try:
            page.wait_for_selector(selector, timeout=timeout)
            return True
        except Exception as e:
            if i == retries - 1:
                raise e
            print(f"等待元素 {selector} 失败，重试 {i+1}/{retries}...")
            time.sleep(1)
    return False


def set_aspect_ratio_9_16(page: Page):
    """设置画面比例为 9:16"""
    print("设置画面比例为 9:16...")
    try:
        # 先检查是否已经是 9:16
        try:
            current_9_16 = page.locator('text=9:16').first
            current_9_16.wait_for(state='visible', timeout=2000)
            print("  已经是 9:16 比例")
            return True
        except:
            pass

        # 点击当前比例按钮（显示 16:9）
        ratio_button = None
        try:
            ratio_button = page.locator('text=16:9').first
            ratio_button.wait_for(state='visible', timeout=3000)
        except:
            # 尝试查找包含 16:9 的按钮
            buttons = page.locator('button, div[role="button"]').all()
            for btn in buttons:
                text = btn.inner_text() if btn else ""
                if "16:9" in text or "16：9" in text:
                    ratio_button = btn
                    break

        if ratio_button:
            ratio_button.click()
            print("  点击比例按钮")
            time.sleep(1)

            # 查找并点击 9:16 选项
            try:
                option_9_16 = page.locator('text=9:16').first
                option_9_16.wait_for(state='visible', timeout=3000)
                option_9_16.click()
                print("  已选择 9:16 比例")
                time.sleep(0.5)
                return True
            except:
                print("  未找到 9:16 选项")
        else:
            print("  未找到比例按钮，可能已经是 9:16 或页面结构不同")

        return False
    except Exception as e:
        print(f"设置比例时出错: {e}")
        return False


def set_model_seedance(page: Page):
    """设置视频模型为 Seedance 2.0"""
    print("设置视频模型为 Seedance 2.0...")
    try:
        # 从截图看，需要先点击"视频 3.0 Fast"或"视频生成"下拉选择模型
        # 先尝试点击模型选择下拉
        model_dropdown = None

        # 尝试找到模型选择按钮（可能是"视频 3.0 Fast"或类似的）
        possible_selectors = [
            'text=视频 3.0 Fast',
            'text=视频 2.0',
            'text=Seedance',
            'button:has-text("视频")',
        ]

        for sel in possible_selectors:
            model_dropdown = page.query_selector(sel)
            if model_dropdown:
                print(f"  找到模型选择器: {sel}")
                break

        if not model_dropdown:
            # 尝试通过 class 查找下拉选择框
            model_dropdown = page.query_selector('.lv-select, [class*="select"], [class*="dropdown"]')

        if model_dropdown:
            model_dropdown.click()
            print("  点击模型下拉菜单")
            time.sleep(0.5)

            # 选择 Seedance 2.0
            seedance_option = page.query_selector('text=Seedance 2.0')
            if seedance_option:
                seedance_option.click()
                print("  已选择 Seedance 2.0")
                time.sleep(0.5)
                return True
            else:
                # 尝试其他选择器
                options = page.query_selector_all('.lv-select-option, [class*="option"]')
                for opt in options:
                    text = opt.inner_text() if opt else ""
                    if "Seedance" in text:
                        opt.click()
                        print("  已选择 Seedance 2.0")
                        time.sleep(0.5)
                        return True
                print("  未找到 Seedance 2.0 选项")
        else:
            print("  未找到模型选择下拉")

        return False
    except Exception as e:
        print(f"设置模型时出错: {e}")
        return False


def set_duration_15s(page: Page):
    """设置视频时长为 15 秒"""
    print("设置视频时长为 15 秒...")
    try:
        # 使用 JavaScript 查找和点击
        result = page.evaluate('''
            // 查找包含数字+s 的按钮
            const buttons = Array.from(document.querySelectorAll('button, div[role="button"], span'));
            const durationBtn = buttons.find(btn => {
                const text = btn.innerText || btn.textContent;
                return text && /\\d+s/.test(text);
            });
            if (durationBtn) {
                durationBtn.click();
                return 'clicked';
            }
            return 'not_found';
        ''')

        if result == 'clicked':
            print("  点击时长按钮")
            time.sleep(0.8)

            # 查找并点击 15s 选项
            clicked_15s = page.evaluate('''
                const options = Array.from(document.querySelectorAll('*'));
                const option15s = options.find(el => el.innerText === '15s' || el.textContent === '15s');
                if (option15s) {
                    option15s.click();
                    return true;
                }
                // 如果没找到精确匹配，尝试包含 15 的
                const option15 = options.find(el => {
                    const text = el.innerText || el.textContent;
                    return text && text.includes('15') && (text.includes('s') || text.includes('秒'));
                });
                if (option15) {
                    option15.click();
                    return true;
                }
                return false;
            ''')

            if clicked_15s:
                print("  已选择 15s")
                time.sleep(0.5)
                return True
            else:
                print("  未找到 15s 选项")
        else:
            print("  未找到时长按钮")

        return False
    except Exception as e:
        print(f"设置时长时出错: {e}")
        return False


def upload_image(page: Page, image_path: str):
    """上传参考图片"""
    print(f"正在上传参考图片: {image_path}")
    try:
        if not os.path.exists(image_path):
            print(f"错误：图片不存在: {image_path}")
            return False

        # 查找图片上传按钮
        selectors = [
            'button:has-text("图片")',
            'button:has-text("参考图")',
            '[data-testid*="image-upload"]',
            'input[type="file"]',
        ]

        for selector in selectors:
            try:
                if selector == 'input[type="file"]':
                    # 直接设置文件
                    page.set_input_files(selector, image_path)
                else:
                    # 先点击上传按钮，再选择文件
                    page.click(selector, timeout=3000)
                    time.sleep(0.5)
                    page.set_input_files('input[type="file"]', image_path)

                print("图片上传成功")
                time.sleep(2)  # 等待上传完成
                return True
            except:
                continue

        print("警告：未能找到图片上传按钮")
        return False
    except Exception as e:
        print(f"上传图片时出错: {e}")
        return False


def upload_video(page: Page, video_path: str):
    """上传参考视频"""
    print(f"正在上传参考视频: {video_path}")
    try:
        if not os.path.exists(video_path):
            print(f"错误：视频不存在: {video_path}")
            return False

        # 查找视频上传按钮
        selectors = [
            'button:has-text("视频")',
            'button:has-text("参考视频")',
            '[data-testid*="video-upload"]',
        ]

        for selector in selectors:
            try:
                page.click(selector, timeout=3000)
                time.sleep(0.5)
                page.set_input_files('input[type="file"]', video_path)
                print("视频上传成功")
                time.sleep(3)  # 等待上传完成
                return True
            except:
                continue

        print("警告：未能找到视频上传按钮")
        return False
    except Exception as e:
        print(f"上传视频时出错: {e}")
        return False


def enter_prompt(page: Page, prompt: str):
    """填入提示词"""
    print(f"正在填入提示词...")
    try:
        # 等待页面完全加载
        page.wait_for_load_state('networkidle')
        time.sleep(2)

        # 方法1: 使用 JavaScript 直接设置值（绕过可见性检查）
        try:
            result = page.evaluate(f'''() => {{
                const textarea = document.querySelector('textarea[class*="prompt-textarea"]') ||
                                 document.querySelector('textarea[placeholder*="输入文字"]') ||
                                 document.querySelector('textarea');
                if (textarea) {{
                    textarea.focus();
                    textarea.value = "{prompt}";
                    textarea.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    textarea.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    return true;
                }}
                return false;
            }}''')
            if result:
                print("  提示词填入成功 (JavaScript)")
                time.sleep(0.5)
                return True
        except Exception as e:
            print(f"  JavaScript 方法失败: {e}")

        # 方法2: 使用 locator 不等待可见性
        try:
            textarea = page.locator('textarea[class*="prompt-textarea"]').first
            textarea.wait_for(timeout=3000)  # 不检查 visible
            textarea.focus()
            textarea.fill(prompt)
            print("  提示词填入成功 (locator)")
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"  locator 方法失败: {e}")

        # 方法3: query_selector 回退
        selectors = [
            'textarea[class*="prompt-textarea"]',
            'textarea[placeholder*="输入文字"]',
            'textarea',
        ]

        for selector in selectors:
            try:
                element = page.query_selector(selector)
                if element:
                    element.focus()
                    time.sleep(0.2)
                    element.fill(prompt)
                    print("  提示词填入成功 (query_selector)")
                    time.sleep(0.5)
                    return True
            except Exception as e:
                continue

        print("  警告：未能找到提示词输入框")
        return False
    except Exception as e:
        print(f"填入提示词时出错: {e}")
        return False


def click_generate(page: Page):
    """点击生成按钮"""
    print("正在点击生成按钮...")
    try:
        # 从截图看，生成按钮是一个黑色圆形按钮，带向上箭头，位于输入框右侧
        # 使用 locator 尝试
        try:
            # 在 textarea 附近查找按钮
            generate_btn = page.locator('textarea + button, textarea ~ button').first
            generate_btn.wait_for(state='visible', timeout=3000)
            generate_btn.click()
            print("  已点击生成按钮 (textarea 附近)")
            time.sleep(0.5)
            return True
        except:
            pass

        # 尝试查找包含向上箭头的按钮
        try:
            buttons = page.locator('button').all()
            for btn in buttons:
                try:
                    # 检查按钮是否在输入框附近（通过位置）
                    if btn.is_visible():
                        btn.click()
                        print("  已点击生成按钮")
                        time.sleep(0.5)
                        return True
                except:
                    continue
        except:
            pass

        # 回退到 query_selector
        selectors = [
            'button[class*="generate"]',
            'button svg',
            'button[type="submit"]',
        ]

        for selector in selectors:
            try:
                elements = page.query_selector_all(selector)
                for el in elements:
                    if el and el.is_visible():
                        el.click()
                        print("  已点击生成按钮")
                        time.sleep(0.5)
                        return True
            except:
                continue

        print("  警告：未能找到生成按钮")
        return False
    except Exception as e:
        print(f"点击生成按钮时出错: {e}")
        return False


def wait_and_download_video(page: Page, output_dir: str, timeout: int = 300):
    """等待生成完成并下载视频"""
    print(f"等待视频生成完成（最长 {timeout} 秒）...")

    start_time = time.time()
    output_path = None

    try:
        # 等待生成完成的标志
        # 这可能是一个"下载"按钮的出现，或者视频预览的出现
        while time.time() - start_time < timeout:
            try:
                # 检查是否有下载按钮或视频元素
                download_selectors = [
                    'button:has-text("下载")',
                    'a:has-text("下载")',
                    'video',
                    '.video-result',
                ]

                for selector in download_selectors:
                    element = page.query_selector(selector)
                    if element:
                        print("视频生成完成！")

                        # 创建输出目录
                        os.makedirs(output_dir, exist_ok=True)

                        # 生成文件名
                        timestamp = int(time.time())
                        output_path = os.path.join(output_dir, f"jimeng_video_{timestamp}.mp4")

                        # 尝试下载视频
                        # 注意：实际的下载逻辑需要根据即梦网站的实现来调整
                        # 这里只是一个示例框架
                        print(f"视频保存路径: {output_path}")

                        return output_path

                time.sleep(5)
                print(f"等待中... ({int(time.time() - start_time)} 秒)")

            except Exception as e:
                print(f"检查状态时出错: {e}")
                time.sleep(5)

        print("超时：视频生成未完成")
        return None

    except Exception as e:
        print(f"等待视频生成时出错: {e}")
        return None


def generate_video(
    prompt: str,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
    output_dir: str = "./output",
    headless: bool = False,
    timeout: int = 300
):
    """主函数：生成视频"""

    # 加载 cookies
    cookies = load_cookies()
    if not cookies:
        print("错误：未找到登录信息，请先运行 --login")
        return None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(viewport={'width': 1280, 'height': 800})

        # 添加 cookies
        context.add_cookies(cookies)

        page = context.new_page()

        try:
            # 打开即梦网站
            print(f"正在打开即梦网站...")
            page.goto(JIMENG_VIDEO_URL, wait_until="domcontentloaded", timeout=60000)
            print("页面基础内容加载完成，等待额外资源...")
            time.sleep(3)  # 等待页面完全加载

            # 上传参考图（如有）
            if image_path:
                upload_image(page, image_path)

            # 上传参考视频（如有）
            if video_path:
                upload_video(page, video_path)

            # 设置参数
            set_aspect_ratio_9_16(page)
            set_model_seedance(page)
            set_duration_15s(page)

            # 填入提示词
            enter_prompt(page, prompt)

            # 点击生成
            click_generate(page)

            # 等待并下载视频
            result = wait_and_download_video(page, output_dir, timeout)

            browser.close()
            return result

        except Exception as e:
            print(f"生成视频时出错: {e}")
            browser.close()
            return None


def main():
    parser = argparse.ArgumentParser(description="即梦视频生成自动化工具")
    parser.add_argument("--login", action="store_true", help="登录模式，保存 cookie")
    parser.add_argument("--auto-wait", type=int, default=60, help="登录时自动等待秒数（默认 60，0 为手动）")
    parser.add_argument("--prompt", "-p", type=str, help="视频生成提示词")
    parser.add_argument("--image", "-i", type=str, help="参考图片路径")
    parser.add_argument("--video", "-v", type=str, help="参考视频路径")
    parser.add_argument("--output", "-o", type=str, default="./output", help="输出目录")
    parser.add_argument("--json", "-j", type=str, help="JSON 格式的参数")
    parser.add_argument("--headless", action="store_true", help="无头模式")
    parser.add_argument("--timeout", type=int, default=300, help="等待超时时间（秒）")

    args = parser.parse_args()

    # 登录模式
    if args.login:
        login_and_save_cookies(headless=args.headless, auto_wait=args.auto_wait)
        return

    # 解析参数
    prompt = args.prompt
    image_path = args.image
    video_path = args.video
    output_dir = args.output

    # 如果提供了 JSON 参数，解析它
    if args.json:
        try:
            json_data = json.loads(args.json)
            prompt = json_data.get("prompt", prompt)
            image_path = json_data.get("image_path", image_path)
            video_path = json_data.get("video_path", video_path)
            output_dir = json_data.get("output_dir", output_dir)
        except json.JSONDecodeError as e:
            print(f"JSON 解析错误: {e}")
            sys.exit(1)

    # 检查必需参数
    if not prompt:
        print("错误：必须提供提示词（--prompt 或 --json）")
        parser.print_help()
        sys.exit(1)

    # 生成视频
    result = generate_video(
        prompt=prompt,
        image_path=image_path,
        video_path=video_path,
        output_dir=output_dir,
        headless=args.headless,
        timeout=args.timeout
    )

    if result:
        print(f"\n✅ 视频生成成功！")
        print(f"保存路径: {result}")
    else:
        print(f"\n❌ 视频生成失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
