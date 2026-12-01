---
name: 语音播报系统重写记录
description: '2026-12-01 最终:edge-tts晓晓主通道+逗号级边出字边读+服务端节拍防叠音;iframe JS play()被拦截是致命坑'
type: project
---

# 语音播报方案(2026-12-01 最终版)

**架构**: `write_stream_and_speak`(app.py:1784) 流式出字+逗号/顿号级切分,每段后台线程 edge-tts 合成(重试4次,兜底本地Yaoyao逐句WAV),`_play_silent`(app.py:1752) `st.audio(autoplay=True)`+JS隐藏播放器;**服务端按预计时长节拍渲染防叠音**(_next_play_at:MP3≈24KB/s)。

**Why:** 用户要"边出字边读";JS队列方案(pump/play)实测无声——iframe内JS调play()被Chrome自动播放策略拦截,这是本项目第三次踩同一坑;autoplay=True是唯一可靠通道。

**How to apply:**
- **铁律**:任何要出声的音频必须 `st.audio(autoplay=True)` 渲染,绝不能靠 iframe JS `play()` 触发(会被自动播放策略静默拦截)
- 防叠音用服务端节拍(按字节估算时长+sleep),不要前端队列
- 隐藏播放器:JS找"本iframe的前一个兄弟元素"压高为0,不用display:none(会影响播放)
- pyttsx3 每句独立子线程(同线程第二引擎COM卡死);"改了没生效"先查8517旧进程
- 开关关→开会朗读最新AI气泡(on_change回调+_voice_speak_latest标记)