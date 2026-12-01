# -*- coding: utf-8 -*-
"""测试 SAPI XML 标记是否在 pyttsx3 中生效（音调/停顿），并对比逐句变速效果"""
import pyttsx3, tempfile, os

def synth(text, rate=150):
    eng = pyttsx3.init()
    for v in eng.getProperty("voices"):
        if "Yaoyao" in v.name:
            eng.setProperty("voice", v.id); break
    eng.setProperty("rate", rate)
    fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    eng.save_to_file(text, path); eng.runAndWait()
    size = os.path.getsize(path)
    eng.stop()
    return size, path

s1, _ = synth("今天天气真好，我们一起去公园散步吧。")
print("plain:", s1)

# XML 音调+静音标记：若 XML 不支持，这些符号会被读出来，尺寸/时长明显不同
s2, _ = synth("<pitch middle='-20Hz'>今天天气真好，<silence msec='400'/>我们一起去公园散步吧。</pitch>")
print("xml  :", s2)

# 无标记但带停顿对比组
s3, _ = synth("今天天气真好， 我们一起去公园散步吧。")
print("ctrl :", s3)

print("XML_EFFECTIVE" if abs(s2 - s1) > 15000 else "XML_IGNORED")