import streamlit as st

st.set_page_config(page_title="TTS诊断", page_icon="🔧")

st.title("🔊 语音播报诊断工具")

st.markdown("""
点击下方按钮，会列出浏览器可用音色并测试朗读。
**如果这里没声音，说明是浏览器/系统环境问题，不是应用代码问题。**
""")

import streamlit.components.v1 as components

components.html("""
<div id="diag-out" style="font-size:0.85rem;line-height:1.8;"></div>
<button id="btn-list" style="padding:8px 18px;margin:6px 4px;cursor:pointer;">1️⃣ 列出可用音色</button>
<button id="btn-speak" style="padding:8px 18px;margin:6px 4px;cursor:pointer;">2️⃣ 测试朗读一句话</button>
<script>
(function(){
    var out = document.getElementById('diag-out');
    function log(msg, color){ out.innerHTML += '<div style="color:' + (color||'#333') + ';">' + msg + '</div>'; }

    document.getElementById('btn-list').addEventListener('click', function(){
        out.innerHTML = '';
        var synth = window.speechSynthesis;
        if (!synth) { log('❌ speechSynthesis 不存在', 'red'); return; }
        log('✅ speechSynthesis 可用');
        var voices = synth.getVoices() || [];
        log('音色总数: <b>' + voices.length + '</b>');
        var zh = voices.filter(function(v){ return v.lang && v.lang.toLowerCase().indexOf('zh') === 0; });
        log('中文音色数: <b>' + zh.length + '</b>', zh.length ? '#28a745' : 'red');
        if (!zh.length) log('⚠️ 没有任何中文音色 —— 这就是听不到声音的原因！', 'red');
        zh.slice(0, 15).forEach(function(v){ log('· ' + v.name + ' (' + v.lang + ')'); });
        if (!voices.length) {
            log('音色列表为空，可能还在异步加载，2秒后自动刷新…', '#888');
            setTimeout(function(){ document.getElementById('btn-list').click(); }, 2000);
        }
    });

    document.getElementById('btn-speak').addEventListener('click', function(){
        out.innerHTML = '';
        var synth = window.speechSynthesis;
        if (!synth) { log('❌ speechSynthesis 不存在', 'red'); return; }
        var u = new SpeechSynthesisUtterance('你好，这是语音测试，喵~');
        u.lang = 'zh-CN';
        u.rate = 0.85; u.pitch = 1.1; u.volume = 1.0;
        var zh = (synth.getVoices() || []).filter(function(v){ return v.lang && v.lang.toLowerCase().indexOf('zh') === 0; });
        if (zh.length) u.voice = zh[0];
        u.onstart = function(){ log('▶️ 朗读已开始'); };
        u.onend = function(){ log('✅ 朗读正常结束（你应该听到了声音）', '#28a745'); };
        u.onerror = function(e){ log('❌ 朗读错误: ' + (e && e.error || 'unknown'), 'red'); };
        log('正在调用 speak()…', '#888');
        synth.speak(u);
        setTimeout(function(){
            if (synth.speaking) log('⏳ 引擎报告正在说话中…', '#888');
            else if (!synth.pending && !synth.speaking) log('⚠️ 引擎静默：调用了 speak 但没在说话（常见于无可用音色或页面无交互授权）', '#b8860b');
        }, 1500);
    });
})();
</script>
""", height=400)