"""生成首页全屏背景图 cover_bg.png —— 柔渐变 + 真实黑影猫咪
135度米色→薄荷绿渐变 + 水彩晕染 + 漂浮光点 + 柔白月亮 + 右下角真实黑猫(黑影效果)
配色与聊天页统一：暖米/柔粉/淡紫/薄荷绿治愈系
"""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import random

W, H = 1920, 1080
random.seed(2026)

# ====== 1. 135度渐变：米色 #F7F2EA → 薄荷绿 #E8F5EE ======
c0, c1 = (247, 242, 234), (232, 245, 238)
grad = Image.new("RGB", (64, 64))
gp = grad.load()
for y in range(64):
    for x in range(64):
        t = (x + y) / 126
        gp[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
img = grad.resize((W, H), Image.LANCZOS).convert("RGBA")

# ====== 2. 水彩晕染（6处，同聊天页卡片色系） ======
blobs = [
    (320, 220, 380, (238, 232, 248, 40)),   # 淡紫
    (1550, 200, 360, (248, 232, 238, 36)),  # 淡粉
    (960, 480, 460, (255, 248, 238, 26)),   # 暖白
    (1680, 720, 380, (232, 238, 248, 32)),  # 淡蓝
    (220, 820, 360, (232, 248, 238, 34)),   # 淡绿
    (700, 150, 300, (245, 235, 250, 30)),   # 淡紫粉
]
for cx, cy, r, color in blobs:
    b = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
    ImageDraw.Draw(b).ellipse([0, 0, r * 2, r * 2], fill=color)
    b = b.filter(ImageFilter.GaussianBlur(90))
    img.paste(b, (cx - r, cy - r), b)

# ====== 3. 漂浮光点（70个） ======
spot_colors = [(255, 250, 235), (255, 240, 220), (240, 235, 250), (230, 245, 235), (250, 235, 240)]
for _ in range(70):
    x, y = random.randint(40, W - 40), random.randint(40, H - 40)
    r = random.randint(3, 14)
    color = random.choice(spot_colors)
    alpha = random.randint(20, 70)
    s = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse([0, 0, r * 2, r * 2], fill=(color[0], color[1], color[2], alpha))
    s = s.filter(ImageFilter.GaussianBlur(max(1, r // 3)))
    img.paste(s, (x - r, y - r), s)

# ====== 4. 左上角柔白小月亮 ======
moon = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
ImageDraw.Draw(moon).ellipse([50, 50, 170, 170], fill=(255, 252, 240, 55))
moon = moon.filter(ImageFilter.GaussianBlur(32))
img.paste(moon, (70, 50), moon)

# ====== 5. 右下角真实黑影猫咪 ======
cat = Image.open("cat_shadow.jpg").convert("RGB")
# 裁剪到猫的主体区域（暗色像素集中区 x:140-1020, y:180-1380）
cat = cat.crop((110, 150, 1050, 1400))
# 先从原图生成亮度遮罩：猫暗(不透明) 天空亮(透明)，平滑过渡羽化边缘
gray = cat.convert("L")
mask = gray.point(lambda v: max(0, min(255, int((82 - v) * 6))))
mask = mask.filter(ImageFilter.GaussianBlur(8))
# 色调处理：去蓝残留 + 压暗增强黑影感 + 叠加深紫调(呼应主题色 #6C5B7B)
cat = ImageEnhance.Color(cat).enhance(0.12)
cat = ImageEnhance.Brightness(cat).enhance(0.68)
purple = Image.new("RGB", cat.size, (92, 76, 112))
cat = Image.blend(cat, purple, 0.32)
cat = cat.convert("RGBA")
cat.putalpha(mask)
# 轻微柔化融入梦幻场景
cat = cat.filter(ImageFilter.GaussianBlur(1.5))
# 缩放放置到右下角（底部略微切掉，自然"坐在画面边缘"）
CAT_W = 480
CAT_H = int(cat.size[1] * CAT_W / cat.size[0])
cat = cat.resize((CAT_W, CAT_H), Image.LANCZOS)
cx = W - CAT_W - 50
cy = H - CAT_H + 40
img.paste(cat, (cx, cy), cat)

# ====== 6. 整体柔化 + 极淡白纱（保证文字可读） ======
img = img.filter(ImageFilter.GaussianBlur(1.2))
veil = Image.new("RGBA", (W, H), (255, 255, 255, 28))
img = Image.alpha_composite(img, veil)

img.convert("RGB").save("cover_bg.png", "PNG", quality=95)
print("COVER_BG_OK size:", img.size)