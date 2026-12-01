# -*- coding: utf-8 -*-
"""edge-tts 连通成功率测试:连跑4次统计,失败的用本地Yaoyao兜底验证"""
import asyncio, time
import edge_tts

async def gen(text, voice="zh-CN-XiaoxiaoNeural"):
    communicate = edge_tts.Communicate(text, voice)
    audio = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
    return audio

ok = fail = 0
for i in range(4):
    t0 = time.time()
    try:
        data = asyncio.run(gen("喵~我是你的树洞猫咪，今天过得怎么样呀。"))
        ok += 1
        print(f"#{i+1} OK {len(data)}B {round(time.time()-t0,1)}s")
    except Exception as e:
        fail += 1
        print(f"#{i+1} FAIL {repr(e)[:60]}")
    time.sleep(1)
print(f"SUCCESS_RATE: {ok}/{ok+fail}")

# 兜底:本地Yaoyao逐句
import ast, base64
src = open("app.py", encoding="utf-8").read()
tree = ast.parse(src)
ns = {"io": __import__("io"), "threading": __import__("threading")}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in ("_tts_split_sentences", "_local_tts_wav_b64"):
        exec(compile(ast.Module(body=[node], type_ignores=[]), "x", "exec"), ns)
b64, err = ns["_local_tts_wav_b64"]("喵 我是你的树洞猫咪。今天过得怎么样呀。")
print("FALLBACK:", "OK " + str(len(base64.b64decode(b64))) + "B" if b64 else "FAIL " + str(err))