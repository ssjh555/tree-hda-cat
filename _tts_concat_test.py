# -*- coding: utf-8 -*-
"""逐句合成 + 静音拼接：模拟真人呼吸停顿。
先合成单句 WAV，读出其采样率/声道/位宽，再生成静音块拼接，验证格式一致性。"""
import pyttsx3, tempfile, os, wave

def synth_sentence(text, rate):
    eng = pyttsx3.init()
    for v in eng.getProperty("voices"):
        if "Yaoyao" in v.name:
            eng.setProperty("voice", v.id); break
    eng.setProperty("rate", rate)
    fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    eng.save_to_file(text, path); eng.runAndWait()
    eng.stop()
    return path

paths = []
# 模拟 AI 回复被拆成的短句；末句语速放慢（语气放缓）
p1 = synth_sentence("今天天气真好呀。", 150)
p2 = synth_sentence("要不要一起去公园走走呢。", 150)
p3 = synth_sentence("我很想听听你的心事。", 138)
paths = [p1, p2, p3]

params = None
frames = []
for p in paths:
    with wave.open(p, "rb") as w:
        if params is None:
            params = w.getparams()
        frames.append((w.getnframes(), w.readframes(w.getnframes())))

rate_hz = params.framerate
width = params.sampwidth
silence = b"\x00" * int(rate_hz * width * 0.45)  # 450ms 呼吸停顿

out = tempfile.mktemp(suffix=".wav")
with wave.open(out, "wb") as w:
    w.setparams(params)
    for i, (_, fr) in enumerate(frames):
        w.writeframes(fr)
        if i < len(frames) - 1:
            w.writeframes(silence)

print("OUT:", os.path.getsize(out), "rate:", rate_hz, "ch:", params.nchannels, "width:", width)
for p in paths:
    os.remove(p)