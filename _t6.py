import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from streamlit.testing.v1 import AppTest
APP = r"C:\Users\33729\Desktop\project (2)\project\app.py"
at = AppTest.from_file(APP, default_timeout=90).run()
print("checkbox:", [(c.key, c.label, c.value) for c in at.checkbox])
at.text_input(key="login_phone").set_value("13800138000").run()
[b for b in at.button if b.key=="get_captcha_btn"][0].click().run()
print("warn:", [w.value for w in at.warning], "| buttons:", [b.key for b in at.button])
at.checkbox(key="agree_privacy").check().run()
[b for b in at.button if b.key=="get_captcha_btn"][0].click().run()
print("dialog opened:", [(t.key,t.label) for t in at.text_input], "| exception:", at.exception)
