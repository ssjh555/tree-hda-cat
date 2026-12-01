# -*- coding: utf-8 -*-
"""验证 _tts_clean 清洗效果 + 用清洗后文本合成一段 WAV 试听"""
import ast, re

src = open("app.py", encoding="utf-8").read()
tree = ast.parse(src)
fn = None
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name == "_tts_clean":
        fn = node
        break
assert fn, "not found"
import types
mod = types.ModuleType("m")
seg = ast.get_source_segment(src, fn)
exec("import re\n" + seg, mod.__dict__)
t = mod._tts_clean("喵~ 我**好开心**呀！🐾 你今天过得怎么样？(抱抱) **爱心** ~")
print("CLEANED:", repr(t))

# 试合成
import pyttsx3, tempfile, os
eng = pyttsx3.init()
for v in eng.getProperty("voices"):
    if "Yaoyao" in v.name:
        eng.setProperty("voice", v.id); break
eng.setProperty("rate", 150)
fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
eng.save_to_file(t, path); eng.runAndWait()
print("WAV_SIZE:", os.path.getsize(path))