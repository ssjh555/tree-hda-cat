"""测试 pyttsx3 在子线程中 save_to_file 是否可用（Streamlit 脚本线程同理）"""
import threading
import time

def worker():
    try:
        import pyttsx3
        eng = pyttsx3.init()
        voices = eng.getProperty('voices')
        for v in voices:
            if 'Yaoyao' in v.name:
                eng.setProperty('voice', v.id)
                break
        eng.setProperty('rate', 150)
        eng.save_to_file('你好呀，我是树洞猫咪，这是本地语音测试喵。', '_tts_out.wav')
        eng.runAndWait()
        eng.stop()
        import os
        print('WAV_SIZE', os.path.getsize('_tts_out.wav'))
    except Exception as e:
        print('THREAD_ERR', repr(e))

t = threading.Thread(target=worker)
t.start()
t.join(timeout=15)
print('DONE timeout_alive=', t.is_alive())