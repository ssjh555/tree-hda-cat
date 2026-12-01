# -*- coding: utf-8 -*-
"""测试智谱 cogtts 云端语音合成是否可用"""
from openai import OpenAI

try:
    import tomllib as _tl
except ImportError:
    import tomli as _tl
with open(".streamlit/secrets.toml", "rb") as _f:
    sec = _tl.load(_f)
key = sec.get("ZHIPU_API_KEY") or ""
url = sec.get("ZHIPU_BASE_URL") or "https://open.bigmodel.cn/api/paas/v4/"
print("base_url =", url)

client = OpenAI(api_key=key, base_url=url, timeout=30)

try:
    resp = client.audio.speech.create(
        model="cogtts",
        voice="tongtong",
        input="喵~我是你的树洞猫咪，今天过得怎么样呀？",
    )
    data = resp.content  # bytes
    with open("_tts_zhipu_out.wav", "wb") as f:
        f.write(data)
    print("ZHIPU_TTS_OK, bytes =", len(data))
except Exception as e:
    print("ZHIPU_TTS_FAIL:", repr(e))