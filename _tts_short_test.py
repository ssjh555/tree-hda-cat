# -*- coding: utf-8 -*-
"""逐句测试 app.py 拆出的三句,定位哪句卡死"""
import threading, tempfile, os, time

def try_synth(s):
    done = []
    def _w():
        import pyttsx3
        eng = pyttsx3.init()
        for v in eng.getProperty("voices"):
            if "Yaoyao" in v.name:
                eng.setProperty("voice", v.id); break
        eng.setProperty("rate", 150)
        fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
        eng.save_to_file(s, path)
        eng.runAndWait()
        eng.stop()
        done.append(os.path.getsize(path))
    t = threading.Thread(target=_w, daemon=True)
    t0 = time.time()
    t.start(); t.join(timeout=8)
    print(repr(s), "->", ("OK " + str(done[0]) + "B") if done else "TIMEOUT", round(time.time()-t0, 1), "s")

for s in ["喵 我 好开心 呀！", "你今天过得怎么样？", "抱抱", "好的"]:
    try_synth(s)