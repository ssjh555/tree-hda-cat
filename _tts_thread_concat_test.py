# -*- coding: utf-8 -*-
"""对照实验:逐句+独立引擎+子线程,定位哪一步卡死"""
import threading, tempfile, os, wave, time

def worker(idx, rates):
    import pyttsx3
    eng = pyttsx3.init()
    for v in eng.getProperty("voices"):
        if "Yaoyao" in v.name:
            eng.setProperty("voice", v.id); break
    eng.setProperty("rate", rates)
    fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    eng.save_to_file("这是第%d句测试。今天天气真好呀。要不要一起去公园走走呢。我很想听听你的心事。" % idx, path)
    eng.runAndWait()
    eng.stop()
    print("sent", idx, "size:", os.path.getsize(path))

t0 = time.time()
# 实验1: 子线程内逐句,每句独立引擎
def worker_multi():
    for i in range(3):
        worker(i, 150)
    print("MULTI_IN_THREAD elapsed:", round(time.time()-t0, 1))

t = threading.Thread(target=worker_multi, daemon=True)
t.start()
t.join(timeout=40)
print("done, thread alive:", t.is_alive(), "elapsed:", round(time.time()-t0, 1))