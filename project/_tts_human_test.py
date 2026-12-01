# -*- coding: utf-8 -*-
"""端到端:提取 app.py 真实的 generate_audio/_tts_clean 跑完整链路"""
import ast, asyncio, base64

src = open("app.py", encoding="utf-8").read()
tree = ast.parse(src)
print("COMPILE_OK")
ns = {"io": __import__("io"), "threading": __import__("threading"),
      "asyncio": asyncio, "edge_tts": __import__("edge_tts")}
need = {"_tts_clean", "generate_audio"}
found = set()
for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in need:
        exec(compile(ast.Module(body=[node], type_ignores=[]), "app_extract", "exec"), ns)
        found.add(node.name)
assert found == need, found

clean = ns["_tts_clean"]("喵~ 我**好开心**呀！🐾 你今天过得怎么样？(抱抱)")
print("CLEANED:", clean)

# 模拟 auto_speak 主通道(含重试)
for attempt in range(2):
    try:
        data = asyncio.run(ns["generate_audio"](clean))
        print("EDGE_MAIN_OK bytes:", len(data), "attempt:", attempt + 1)
        open("_tts_edge_main_out.mp3", "wb").write(data)
        break
    except Exception as e:
        print("EDGE_FAIL:", repr(e)[:80])
else:
    print("EDGE_ALL_FAIL")