"""临时测试：验证图形验证码生成函数正常工作"""
import random
from PIL import Image, ImageDraw, ImageFont

def _get_captcha_font(size=36):
    for _fp in [
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]:
        import os
        if os.path.exists(_fp):
            try:
                return ImageFont.truetype(_fp, size)
            except Exception:
                continue
    return ImageFont.load_default()

def generate_captcha_image(code: str):
    import io, base64
    width, height = 180, 60
    img = Image.new('RGB', (width, height), color=(243, 236, 248))
    draw = ImageDraw.Draw(img)
    for _ in range(3):
        x1, y1 = random.randint(0, width // 3), random.randint(0, height)
        x2, y2 = random.randint(width // 2, width), random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)],
                  fill=(random.randint(150, 200), random.randint(140, 190), random.randint(170, 210)),
                  width=2)
    for _ in range(80):
        draw.point((random.randint(0, width - 1), random.randint(0, height - 1)),
                   fill=(random.randint(120, 200), random.randint(120, 200), random.randint(140, 210)))
    font = _get_captcha_font(36)
    try:
        _resample = Image.Resampling.BICUBIC
    except AttributeError:
        _resample = Image.BICUBIC
    for i, ch in enumerate(code):
        char_img = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
        ImageDraw.Draw(char_img).text(
            (6, 2), ch, font=font,
            fill=(random.randint(60, 130), random.randint(50, 110), random.randint(100, 160)))
        char_img = char_img.rotate(random.randint(-25, 25), expand=False, resample=_resample)
        img.paste(char_img, (10 + i * 40, random.randint(2, 10)), char_img)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return base64.b64encode(buf.getvalue()).decode()

# 测试
code = "A7K2"
b64 = generate_captcha_image(code)
print(f"CAPTCHA_TEST_OK code={code} b64_len={len(b64)} starts_with={b64[:20]}")