import base64
import io
import json
import os
import random
import re
import sys
import time
import types
import uuid

base = r"C:\Users\33729\Desktop\project (2)\project"
src = io.open(os.path.join(base, "app.py"), "r", encoding="utf-8").read()
start = src.index("# ==================== 语音播报（浏览器原生语音")
end = src.index("# 验证码在主脚本中生成并发送")
block = src[start:end]

calls = []


def fake_html(html, height=1, **kw):
    calls.append({"html": html, "height": height, "kw": kw})


st_mod = types.ModuleType("streamlit")
comp_v1 = types.ModuleType("streamlit.components.v1")
comp_v1.html = fake_html
sys.modules["streamlit"] = st_mod
sys.modules["streamlit.components"] = types.ModuleType("streamlit.components")
sys.modules["streamlit.components.v1"] = comp_v1

ns = {"re": re, "json": json, "uuid": uuid, "base64": base64, "time": time,
      "random": random, "components": comp_v1, "__name__": "tts_test"}
exec(compile(block, "block", "exec"), ns)

clean = ns["_clean_for_tts"]
split = ns["_tts_split"]
silence = ns["_mp3_silence"]
first = ns["_mp3_first_frame"]
natural = ns["_tts_synthesize_natural"]
seg_opts = ns["_tts_seg_opts"]
style_num = ns["_tts_style_num"]

HEAD = bytes.fromhex("fff364c4")
FLEN = 144


def fake_mp3(n_frames):
    """造一条真格式的 mp3：MPEG-2 Layer III / 24kHz / 48kbps / 144 字节一帧。"""
    frame = HEAD + bytes([0x11, 0x22, 0x33, 0x44]) * ((FLEN - 4) // 4)
    return frame * n_frames


ok, bad = [], []


def check(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  PASS  " if cond else "  FAIL  ") + name + (("  " + extra) if extra else ""))


print("== 1. 分句与停顿 ==")
s = "听到你这么说，我心里突然揪了一下。你愿意多跟我说说吗？"
segs = split(clean(s))
check("两句话切成两段", len(segs) == 2, str(segs))
check("问句停顿 460ms", segs[-1][1] == 460, str(segs[-1]))
check("陈述句停顿 380ms", segs[0][1] == 380, str(segs[0]))
check("问句结尾保留问号", segs[-1][0].endswith("？"))

segs2 = split(clean("嗯。"))
check("单句只剩一段", len(segs2) == 1)

long_one = "我今天被组长当着所有人面说了一顿，明明那个表不是我做的，我真的特别委屈"
segs3 = split(clean(long_one))
check("长句无句号时按逗号喘一口", len(segs3) == 2, str(len(segs3)))

print("== 2. 文本清理（markdown / 动作词 / 括号） ==")
cb = clean("（猫咪歪头看着你）我在呢")
check("整句开头的括号动作被清掉", cb == "我在呢", cb)
check("括号本身不念", "（" not in cb and "）" not in cb, cb)
cb2 = clean("我在呢（轻轻蹭蹭你）别急")
check("句中括号换成停顿", cb2 == "我在呢；别急", cb2)
check("中文括号内容不残留", "蹭" not in cb2, cb2)
cb3 = clean("今天很累吧？(叹气)")
check("英文括号内容不残留", "叹气" not in cb3 and "(" not in cb3, cb3)
cb4 = clean("【重点】别急")
check("【】内容被清掉", cb4 == "别急", cb4)
cb5 = clean("[note] 好")
check("[] 内容被清掉", cb5 == "好", cb5)
cb6 = clean("（心理热线：400-161-9995）别怕")
check("括号里的热线号码必须留下", "四零零" in cb6 and "九九九五" in cb6, cb6)
cb7 = clean("（轻笑）")
check("只有动作的回复直接不念", cb7 == "", cb7)
cb8 = clean("（未闭合 我在呢")
check("残括号不念成'左括号'", "（" not in cb8, cb8)
c1 = clean("**真的**吗？- 别急\n- 我在呢")
check("星号不残留", "*" not in c1, c1)
check("列表横杠变停顿不残留", "-" not in c1, c1)
c2 = clean("我在的呀（轻轻蹭蹭你），别急")
check("动作词被剔除", "蹭" not in c2, c2)
check("动作词换成停顿", "；" in c2, c2)
c2b = clean("我在呢。（歪头看着你）你今天过得好吗？")
check("不叠出 。；", "。；" not in c2b and c2b == "我在呢。你今天过得好吗？", c2b)
c3 = clean("你可以打 400-161-9995 这个电话")
check("热线号码不被吞", "四零零" in c3 and "九九九五" in c3, c3)
check("热线逐位念，不念成数字或'到'", not any(ch.isdigit() for ch in c3) and "到" not in c3, c3)
check("区间仍念'到'", clean("等 3-5 分钟") == "等 3 到 5 分钟", clean("等 3-5 分钟"))
c4 = clean("# 标题\n*斜体*\n> 引用")
check("井号星号尖括号不残留", not re.search(r"[#*>]", c4), c4)

print("== 3. 静音帧与拼接 ==")
check("帧头可解析", first(fake_mp3(4)) is not None)
info = first(fake_mp3(4))
check("帧长 144", info[1] == 144, str(info[1]))
check("每帧 24ms", abs(info[3] - 24.0) < 0.01, str(info[3]))
sil = silence(480, HEAD, FLEN)
check("480ms 静音=20帧", len(sil) == 20 * FLEN, str(len(sil)))
check("静音帧负载全零", all(
    all(b == 0 for b in sil[i + 4:i + FLEN]) for i in range(0, len(sil), FLEN)
))

# 用假合成替换网络，验证拼接长度与帧对齐
ns["_tts_synthesize"] = lambda text, rate="-10%", pitch="+2Hz", volume=1.0: fake_mp3(10)
out = natural("第一句。第二句！", emotion="难过")
check("拼接成功", out is not None)
check("整条帧对齐", len(out) % FLEN == 0, str(len(out) % FLEN))
n_frames = len(out) // FLEN
# 120ms 前导(5) + 10 + 380ms(16) + 10 + 80ms(3) = 44 帧
check("总帧数=5+10+16+10+3", n_frames == 44, str(n_frames))
plain = 20 * FLEN
check("比不插停顿长约 120%%", len(out) > plain * 1.5, "%d vs %d" % (len(out), plain))

print("== 4. 语气微调 ==")
r0, p0, _ = seg_opts(-10, 2, 1.0, 0, 2, "我在呢。")
check("开场更慢更低", int(r0.rstrip("%")) < -10 and int(p0.rstrip("Hz")) < 2, r0 + " " + p0)
r1, p1, _ = seg_opts(-10, 2, 1.0, 1, 2, "你还好吗？")
check("问句音调上扬", int(p1.rstrip("Hz")) > 2, p1)
r2, p2, _ = seg_opts(-10, 2, 1.0, 1, 2, "我在呢。")
check("收尾放慢", int(r2.rstrip("%")) < -10, r2)
lo = style_num("难过")
hi = style_num("开心")
check("难过比开心慢", int(lo[0]) < int(hi[0]), "%s vs %s" % (lo[0], hi[0]))
check("基准语速默认 -10%", -12 <= style_num("")[0] <= -8, str(style_num("")))

print("== 5. 一键链路（auto_speak 现在纯浏览器原生） ==")
seen = {}
ns["_tts_synthesize_natural"] = lambda text, emotion="": (seen.setdefault("nat", text), fake_mp3(20))[1]
ns["_tts_synthesize"] = lambda *a, **k: fake_mp3(30)
calls.clear()
ns["auto_speak"]("我在呢。（歪头看着你）你今天过得好吗？", "焦虑")
ns["auto_speak"]("我在呢。（歪头看着你）你今天过得好吗？", "焦虑")
check("不再走后端合成", "nat" not in seen)
check("注入了一段 html", len(calls) == 2, str(len(calls)))
h = calls[0]["html"]
check("走浏览器原生", "speechSynthesis" in h)
check("写死 cancel 打断", "synth.cancel()" in h)
check("不再插 audio 元素", "<audio" not in h and "createElement('audio')" not in h)
check("无内联音频", "base64," not in h)
check("动作词没被念", "歪头" not in h, h[:80])
check("两次渲染内容不同 → iframe 必重载", calls[0]["html"] != calls[1]["html"])

print()
print("通过 %d 项，失败 %d 项" % (len(ok), len(bad)))
if bad:
    print("失败项：", bad)
    sys.exit(1)
