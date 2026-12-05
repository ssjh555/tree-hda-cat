import io, os, sys, types, json, re, uuid, base64, time, random

base = r"C:\Users\33729\Desktop\project (2)\project"
src = io.open(os.path.join(base, "app.py"), "r", encoding="utf-8").read()
start = src.index("# ==================== 语音播报（浏览器原生语音")
end = src.index("# 验证码在主脚本中生成并发送")
block = src[start:end]

calls = []


def fake_html(html, height=1, **kw):
    calls.append({"html": html, "height": height, "kw": kw})


st_mod = types.ModuleType("streamlit")
comp_mod = types.ModuleType("streamlit.components")
comp_v1 = types.ModuleType("streamlit.components.v1")
comp_v1.html = fake_html
sys.modules["streamlit"] = st_mod
sys.modules["streamlit.components"] = comp_mod
sys.modules["streamlit.components.v1"] = comp_v1

ns = {"re": re, "json": json, "uuid": uuid, "base64": base64, "time": time, "random": random,
      "components": comp_v1, "__name__": "tts_test"}
exec(compile(block, "block", "exec"), ns)

clean, auto_speak, stop_speak = ns["_clean_for_tts"], ns["auto_speak"], ns["stop_speak"]
style = ns["_tts_style"]
FAKE_MP3 = (b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\xff\xfb\x90\x00" * 400)

# 0) 情绪 → 语气：低落更慢更轻，轻快略上扬，默认居中；随机抖动有界
low = [style("难过") for _ in range(20)]
tense = [style("焦虑") for _ in range(20)]
bright = [style("开心") for _ in range(20)]
dflt = [style("") for _ in range(20)]
r = lambda lst: [int(x[0].rstrip("%")) for x in lst]
assert max(r(low)) <= -9, r(low)
assert min(r(bright)) >= -6, r(bright)
assert all(x[2] < 1.0 for x in low), "低落必须更轻"
assert all(x[2] == 1.0 for x in bright)
assert r(low) != r(low)[:1] * len(r(low)), "应该带轻微随机抖动，不能每句一模一样"
assert len(set(r(dflt))) > 1
print("style OK: low=%s bright=%s default=%s" % (r(low)[:3], r(bright)[:3], r(dflt)[:3]))

# 1) 文本清洗 + 读法规范化
assert clean("🐱 你好 **世界** #话题 > 引用 😊") == "你好 世界 话题 引用"
assert clean("等 3-5 分钟") == "等 3 到 5 分钟", clean("等 3-5 分钟")
assert "破折号" not in clean("别怕——我在") and "，" in clean("别怕——我在")
assert clean("他说：“别怕”") == "他说：别怕"
assert clean("第一行\n第二行") == "第一行 第二行"          # 换行当空格，不再凭空多一句停顿
assert clean("真的吗？？") == "真的吗？", clean("真的吗？？")   # 连标点收成一个
assert clean("好啊！！") == "好啊！", clean("好啊！！")
assert clean("行吧，，我知道了") == "行吧，我知道了", clean("行吧，，我知道了")
assert clean("太好了！。我真开心") == "太好了。我真开心", clean("太好了！。我真开心")
assert clean("🐱🐾😊") == "", clean("🐱🐾😊")                # Emoji 全清，别让引擎卡住
assert clean(None) == ""
print("clean OK")

# 2) 主链路：纯浏览器原生朗读，不发任何合成请求，零控件
ns["_HTML_KEY_SUPPORTED"] = True      # 模拟支持 key 的新版 streamlit
called = {"n": 0}


def boom(*a, **kw):
    called["n"] += 1
    return FAKE_MP3


ns["_tts_synthesize"] = boom
calls.clear()
auto_speak("第一句：猫咪在这里。")
assert len(calls) == 1, calls
h = calls[0]["html"]
assert called["n"] == 0, "还在调后端合成（应该彻底停用 edge-tts）"
assert "speechSynthesis" in h, "没走浏览器原生朗读"
assert "synth.cancel()" in h, "必须写死 cancel 打断上一句"
assert "<audio" not in h and "createElement('audio')" not in h, "不应再插 audio 元素"
assert "Data" not in h and "base64," not in h, "不应再有内联音频"
assert "controls" not in h
assert calls[0]["kw"].get("key", "").startswith("tts-"), calls[0]["kw"]
assert "cat-tts-core" in h, "引擎没注入父页面"
print("browser-native OK（零后端、零控件）")

# 3) 语速/音调默认就在 0.87 / 1.05 附近（带极小抖动，防复读机）
rate = float(h.split('"rate": ')[1].split(",")[0])
pitch = float(h.split('"pitch": ')[1].split(",")[0])
assert 0.85 <= rate <= 0.89, rate
assert 1.04 <= pitch <= 1.06, pitch
print("voice params OK（rate=%.3f pitch=%.3f）" % (rate, pitch))

# 3b) 整段入队：句子切好、句间不再留定时器空白（这是"听着卡带"的元凶）
calls.clear()
auto_speak("别怕，我在呢。你今天过得好吗？", "难过")
hh = calls[0]["html"]
assert '"parts"' in hh, "没有分句参数"
assert '"gap": 0' in hh and '"gap": 420' not in hh, "仍在用定时器留白"
assert '别怕，我在呢。' in hh and '你今天过得好吗？' in hh, "分句内容不对"
print("parts OK（整段入队，无定时器留白）")

# 3c) 长文本必须切成 ≤50 字的短句（Chrome 单条 ~15 秒会掐断）
long_text = "今天天气不错呀，我们出去走走吧。" * 12
parts = ns["build_browser_parts"](ns["_clean_for_tts"](long_text))
assert parts and all(len(p["t"]) <= 50 for p in parts), [len(p["t"]) for p in parts]
assert "".join(p["t"] for p in parts).replace(" ", "") == \
       ns["_clean_for_tts"](long_text).replace(" ", ""), "切句后内容有丢失"
print("chunk OK（%d 字 → %d 句，最长 %d 字）"
      % (len(ns["_clean_for_tts"](long_text)), len(parts), max(len(p["t"]) for p in parts)))

# 4) 两次回复 → 内容必不同（token 逐次变化，iframe 才会重载）
calls.clear()
auto_speak("第二句：新回复来了。")
auto_speak("第一句：猫咪在这里。")   # 同一句也要重新朗读
assert len(calls) == 2
assert calls[0]["html"] != calls[1]["html"], "同一句第二次内容没变化 → iframe 不会重载"
print("unique token OK")

# 5) 情绪：低落必须更慢更轻，且参数真的传到前端
calls.clear()
auto_speak("降级测试", "难过")
h2 = calls[0]["html"]
assert "__catTTS.say(" in h2, "朗读链路没触发"
assert "@@" not in h2, "占位符没替换干净"
assert '"volume": 0.9' in h2, "低落情绪的音量没传到前端"
lr = float(h2.split('"rate": ')[1].split(",")[0])
assert lr < 0.9, "低落语气没有变慢: %s" % lr
print("emotion OK（低落 rate=%s）" % lr)

# 6) stop：掐音频 + 停合成
calls.clear()
stop_speak()
h3 = calls[-1]["html"]
assert "cat-tts-inline" in h3 and "speechSynthesis.cancel()" in h3 and "__catTTS.stop(" in h3
print("stop OK")

# 7) 空文本不渲染
calls.clear()
auto_speak("")
auto_speak("   ")
assert calls == []
print("empty skip OK")

# 8) 高危拦截：必须先朗读安抚文本，再弹红色警告（之前这里直接 rerun，声音被吞掉）
full = io.open(os.path.join(base, "app.py"), "r", encoding="utf-8").read()
_blk = full[full.index('if st.session_state.get("crisis_just_triggered"):'):]
_blk = _blk[:_blk.index("st.session_state.crisis_just_triggered = False")]
assert "comfort_text = CRISIS_REPLY" in _blk, "没有取出安抚文本"
assert "auto_speak(comfort_text" in _blk, "危机分支没有调用朗读"
assert _blk.index("auto_speak(") < _blk.index("st.error("), "朗读必须发生在 st.error 之前"
assert 'enable_voice' in _blk, "没有尊重语音开关"
# 两条危机入口都要重置 contact_submitted，否则二次危机不弹框也不朗读
assert full.count("st.session_state.contact_submitted = False") >= 3, "危机入口没重置 contact_submitted"
print("crisis speak OK（安抚先读，再弹红框）")

print("ALL TTS UNIT TESTS PASSED")
