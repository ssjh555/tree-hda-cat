# -*- coding: utf-8 -*-
# 删除新 stop_speak 之后残留的旧函数体
import io

PATH = r"c:\Users\33729\Desktop\project (2)\project\app.py"

with io.open(PATH, encoding="utf-8") as f:
    L = f.readlines()

# 旧残留标志：第二个 '停止当前语音播报' docstring 行
doc_lines = [i for i, x in enumerate(L) if "停止当前语音播报" in x]
assert len(doc_lines) == 2, doc_lines
j = doc_lines[1]  # 旧残留 docstring 起点在新函数体内
# 旧残留结尾：从 j 往后第一个 height=1) 行
k = j
while "height=1)" not in L[k]:
    k += 1
del L[j:k + 1]

with io.open(PATH, "w", encoding="utf-8") as f:
    f.write("".join(L))

with io.open(PATH, encoding="utf-8") as f:
    content = f.read()
assert content.count("def stop_speak") == 1
assert "__catTtsQ" not in content
assert "__catPlaying" not in content
print("CLEAN_DONE", len(L))