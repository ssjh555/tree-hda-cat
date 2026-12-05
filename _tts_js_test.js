// 用假的 speechSynthesis 复刻 Chromium 的两个致命行为，验证内核状态机与情绪参数能否生效
const fs = require('fs');
const path = require('path');

const base = __dirname;
const appSrc = fs.readFileSync(path.join(base, 'app.py'), 'utf8');
const mark = '_TTS_CORE_JS = """';
const s = appSrc.indexOf(mark) + mark.length;
const core = appSrc.slice(s, appSrc.indexOf('"""', s));
const coreFn = new Function('return (' + core + ')')();   // 注意加括号：core 以换行开头，裸 return 会被 ASI 截断

function makeHost(dropWindowMs) {
  const log = { drops: 0, speaks: [], cancels: 0, times: [] };
  let dropUntil = 0;
  let dead = false;                 // = 模拟 Chrome 把队列悄悄清空：后面的句子永远等不到事件
  let alive = Infinity;             // 只让前 N 句真的出声，用来复刻"读到一半被掐断"
  const synth = {
    speaking: false,
    pending: false,
    paused: false,
    getVoices: () => [],
    cancel() {
      log.cancels++;
      synth.speaking = false;
      synth.pending = false;
      dropUntil = Date.now() + dropWindowMs;   // cancel 之后窗口内的 speak 会被静默丢弃
    },
    resume() { synth.paused = false; },
    pause() { synth.paused = true; },
    speak(u) {
      if (Date.now() < dropUntil) { log.drops++; return; }
      if (dead || log.speaks.length >= alive) { synth.speaking = false; return; }   // 排进队列，但永远不出声
      log.speaks.push({ text: u.text, rate: u.rate, pitch: u.pitch, volume: u.volume });
      synth.speaking = true;
      setTimeout(() => { u.onstart && u.onstart(); }, 20);
      setTimeout(() => { synth.speaking = false; u.onend && u.onend(); }, 260);
    },
  };
  function U(text) { this.text = text; }
  const listeners = {};
  const doc = {
    addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
    removeEventListener(t, fn) { listeners[t] = (listeners[t] || []).filter((x) => x !== fn); },
    fire(t) { (listeners[t] || []).slice().forEach((fn) => fn()); },
  };
  const host = { speechSynthesis: synth, SpeechSynthesisUtterance: U, setTimeout, clearTimeout, document: doc };
  coreFn(host);
  return { host, log, doc, unblock: () => { dropUntil = 0; }, kill: () => { dead = true; },
           limit: (n) => { alive = log.speaks.length + n; }, restore: () => { alive = Infinity; } };
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  // 场景 1：cancel 丢句窗口 400ms（远超 260ms）→ 第 1 次被吞，重试救回来
  const a = makeHost(400);
  a.host.__catTTS.say('t1', '第一句：猫咪在这里。');
  await sleep(1400);
  console.log('场景1 被吞=', a.log.drops, ' 出声=', a.log.speaks.length);
  if (a.log.speaks.length !== 1) { throw new Error('场景1：重试没救回来'); }

  // 场景 2：连发两条，第二条必须打断第一条并读新的
  const b = makeHost(0);
  b.host.__catTTS.say('t1', '旧回复');
  await sleep(500);
  b.host.__catTTS.say('t2', '新回复');
  await sleep(1200);
  const seq = b.log.speaks.map((x) => x.text);
  console.log('场景2 出声序列=', JSON.stringify(seq), ' cancel=', b.log.cancels);
  if (seq[seq.length - 1] !== '新回复') { throw new Error('场景2：没读到新回复'); }

  // 场景 3：同一 token 重复执行只读一次
  const c = makeHost(0);
  c.host.__catTTS.say('same', '只读一次');
  c.host.__catTTS.say('same', '只读一次');
  await sleep(900);
  console.log('场景3 出声次数=', c.log.speaks.length);
  if (c.log.speaks.length !== 1) { throw new Error('场景3：重复朗读'); }

  // 场景 4：stop 必须掐掉在途的排队请求（新的契约：空闲时立刻开口，忙碌时的下一句进 260ms 队列）
  const d = makeHost(0);
  d.host.__catTTS.say('t1', '先读的一句');
  await sleep(60);                 // t1 已在说话（speaking=true）
  d.host.__catTTS.say('t2', '排队的新句');   // 忙碌 → 进 260ms 队列
  await sleep(60);
  d.host.__catTTS.stop('stop-1');  // 队列还没到点，必须被清掉
  await sleep(1200);
  const texts = d.log.speaks.map((x) => x.text);
  console.log('场景4 出声序列=', JSON.stringify(texts), ' cancel=', d.log.cancels);
  if (texts.indexOf('排队的新句') >= 0) { throw new Error('场景4：stop 后仍读了排队的句子'); }
  if (d.log.cancels < 2) { throw new Error('场景4：stop 没有调用 cancel'); }

  // 场景 4b：空闲时 say 必须立刻开口（0 延迟），不能等 260ms
  const f = makeHost(0);
  f.host.__catTTS.say('q1', '立刻开口');
  await sleep(40);
  console.log('场景4b 40ms 内出声=', f.log.speaks.length);
  if (f.log.speaks.length !== 1) { throw new Error('场景4b：空闲时没有立刻开口'); }

  // 场景 5：情绪参数必须落到 utterance 上（低落：慢、低、轻）
  const e = makeHost(0);
  e.host.__catTTS.say('e1', '难过的时候', { rate: 0.88, pitch: 0.98, volume: 0.9 });
  await sleep(700);
  const u = e.log.speaks[0];
  console.log('场景5 utterance=', JSON.stringify(u));
  if (!u || u.rate !== 0.88 || u.pitch !== 0.98 || u.volume !== 0.9) { throw new Error('场景5：情绪参数没生效'); }

  // 场景 6：自动朗读被浏览器拦掉 3 次后，等用户手势补读（危机安抚不能就这么没了）
  const g = makeHost(100000);          // 巨大丢句窗口 = 模拟"一直被拦"
  g.host.__catTTS.say('crisis-1', '喵……猫咪在这儿');
  await sleep(2400);                   // 3 次尝试 + 退避约 1.9s，等它挂好手势监听
  console.log('场景6 拦下后出声=', g.log.speaks.length, ' 丢=', g.log.drops);
  if (g.log.speaks.length !== 0) { throw new Error('场景6：前提不成立，应该一声都没出'); }
  g.log.drops = 0;
  g.unblock();                         // 用户手势解除了自动播放限制
  g.doc.fire('pointerdown');           // 学生点一下（或打字）
  await sleep(600);
  console.log('场景6 交互动后出声=', g.log.speaks.length);
  if (g.log.speaks.length !== 1) { throw new Error('场景6：手势后没有补读'); }

  // 场景 7：整段一次入队 —— 两句必须在同一拍里排进去（连续），不再有定时器留白
  const k = makeHost(0);
  k.host.__catTTS.say('p1', '第一句。第二句。', {
    rate: 0.87, pitch: 1.05, volume: 1,
    parts: [{ t: '第一句。', gap: 0 }, { t: '第二句。', gap: 0 }],
  });
  await sleep(1400);
  const seq2 = k.log.speaks.map((x) => x.text);
  console.log('场景7 分句序列=', JSON.stringify(seq2));
  if (seq2.length !== 2 || seq2[0] !== '第一句。' || seq2[1] !== '第二句。') {
    throw new Error('场景7：分句顺序不对');
  }
  const span = k.log.times[1] - k.log.times[0];
  console.log('场景7 入队间隔=', span, 'ms');
  if (span > 80) { throw new Error('场景7：不是一次入队，仍有定时器留白（' + span + 'ms）'); }

  // 场景 8：读到一半队列哑了（Chrome 会悄悄清队列）→ 必须从断点续读，不能从头重读
  const m = makeHost(0);
  m.limit(1);                       // 只有第一句能出声，后两句入队即哑
  m.host.__catTTS.say('mid-1', '第一句。第二句。第三句。', {
    rate: 0.87, pitch: 1.05, volume: 1,
    parts: [{ t: '第一句。', gap: 0 }, { t: '第二句。', gap: 0 }, { t: '第三句。', gap: 0 }],
  });
  await sleep(600);                 // 第一句读完，后两句一声不吭
  console.log('场景8 中断时已读=', JSON.stringify(m.log.speaks.map((x) => x.text)));
  m.restore();                      // 引擎恢复（模拟 Chrome 下一拍又能读了）
  await sleep(3200);                // 等看门狗（2.5s）发现并续读
  const seq3 = m.log.speaks.map((x) => x.text);
  console.log('场景8 出声序列=', JSON.stringify(seq3));
  if (seq3.filter((x) => x === '第一句。').length !== 1) {
    throw new Error('场景8：断点续读变成了从头重读');
  }
  if (seq3[seq3.length - 1] !== '第三句。' || seq3.length !== 3) {
    throw new Error('场景8：中断后没有把剩下的读完（' + JSON.stringify(seq3) + '）');
  }

  console.log('ALL JS STATE-MACHINE TESTS PASSED');
})().catch((err) => { console.error('FAILED:', err.message); process.exit(1); });
