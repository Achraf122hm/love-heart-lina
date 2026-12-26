"use strict";
/* Love Heart for Lina — optimized renderer.
   Words are pre-rendered once as glowing sprites, then drawn with drawImage.
   No per-frame blur, no fillText in the loop, adaptive resolution. */
const PHRASES = [
  ["I love you, %s","Lina"],["Te amo, %s","Lina"],["Je t'aime, %s","Lina"],
  ["Ti amo, %s","Lina"],["Ich liebe dich, %s","Lina"],["Eu te amo, %s","Lina"],
  ["Amo te, %s","Lina"],["Σ' αγαπώ, %s","Λίνα"],["Я тебя люблю, %s","Лина"],
  ["愛してる、%s","リナ"],["사랑해요, %s","리나"],["我爱你，%s","莉娜"],
  ["أحبك يا %s","لينا"],["אני אוהב אותך, %s","לינה"],
  ["मैं तुमसे प्यार करता हूँ, %s","लीना"],["ฉันรักคุณ %s","ลีนา"],
  ["Ik hou van jou, %s","Lina"],["Jag älskar dig, %s","Lina"],
  ["Kocham cię, %s","Lina"],["Səni sevirəm, %s","Lina"],["Nakupenda, %s","Lina"],
  ["Rakastan sinua, %s","Lina"],["Te iubesc, %s","Lina"],["Szeretlek, %s","Lina"],
  ["Ég elska þig, %s","Lina"],["Is breá liom thú, %s","Lina"],
  ["Я тебе кохаю, %s","Ліно"],["Anh yêu em, %s","Lina"]
];
const NAME = "Lina";
const DURATION = 14, INTRO = 2.5, OUTRO_START = 9.5, OUTRO = 2.5;
const FINALE_START = 11.8, FINALE_FADE = 1.0, ROTATION_PERIOD = 10;
const START_YAW = 142.16 * Math.PI / 180;

const canvas = document.getElementById("stage");
const ctx = canvas.getContext("2d", { alpha: false });
let W = 0, H = 0, unit = 0, words = [], sparkles = [], sprites = [];
let startTime = performance.now();
let zoom = 1, dprCap = 2;
const clampZoom = z => Math.min(3, Math.max(0.4, z));

let seed = 14;
function rand(){ seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }

function heartOutline(){
  const pts = [];
  for(let i = 0; i < 360; i++){
    const t = i / 360 * Math.PI * 2;
    const x = Math.pow(Math.sin(t), 3);
    const y = (13*Math.cos(t) - 5*Math.cos(2*t) - 2*Math.cos(3*t) - Math.cos(4*t)) / 16;
    pts.push([x, y - 0.02]);
  }
  return pts;
}
function rowSegments(outline, y){
  const xs = [];
  for(let i = 0; i < outline.length; i++){
    const a = outline[i], b = outline[(i + 1) % outline.length];
    if((a[1] - y) * (b[1] - y) < 0) xs.push(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]));
  }
  xs.sort((p, q) => p - q);
  const segs = [];
  for(let i = 0; i + 1 < xs.length; i += 2) if(xs[i + 1] > xs[i]) segs.push([xs[i], xs[i + 1]]);
  return segs;
}
function phraseText(i){
  const [tpl, native] = PHRASES[i];
  return tpl.replace("%s", native);
}

/* Pre-render each phrase once at 3x with its neon glow baked in. */
function buildSprites(baseSize){
  const SS = 3, pad = baseSize * 0.9;
  sprites = PHRASES.map((_, i) => {
    const text = phraseText(i);
    const meas = document.createElement("canvas").getContext("2d");
    meas.font = "600 " + (baseSize * SS) + "px -apple-system, system-ui, sans-serif";
    const tw = meas.measureText(text).width;
    const c = document.createElement("canvas");
    c.width = Math.ceil(tw + pad * 2 * SS);
    c.height = Math.ceil(baseSize * 2.2 * SS);
    const g = c.getContext("2d");
    g.font = meas.font;
    g.textAlign = "center"; g.textBaseline = "middle";
    g.shadowColor = "rgba(255,110,195,.95)";
    g.shadowBlur = baseSize * 0.55 * SS;
    g.fillStyle = "#ffaae1";
    g.fillText(text, c.width / 2, c.height / 2);
    g.shadowBlur = baseSize * 0.22 * SS;
    g.fillStyle = "#ffd7f0";
    g.fillText(text, c.width / 2, c.height / 2);
    return { c, w: c.width / SS, h: c.height / SS, textW: tw / SS };
  });
}

function buildWords(){
  seed = 14;
  const outline = heartOutline();
  const size = Math.max(12, unit * 0.05);
  buildSprites(size);
  const widths = sprites.map(s => s.textW / unit);
  words = [];
  for(let layer = 0; layer < 2; layer++){
    const light = Math.pow(0.58, layer), depthScale = 0.98 - 0.05 * layer;
    for(let y = 0.72; y > -0.78; y -= size / unit * 0.64){
      for(const [lo, hi] of rowSegments(outline, y)){
        let x = lo, prev = -1, guard = 0;
        while(guard++ < 40){
          const fits = [];
          for(let i = 0; i < PHRASES.length; i++)
            if(i !== prev && x + widths[i] <= hi) fits.push(i);
          if(!fits.length) break;
          const pick = fits[Math.floor(rand() * fits.length)];
          const cx = x + widths[pick] / 2;
          const depth = 0.22 * Math.sqrt(Math.max(0, 1 - cx*cx - y*y)) * depthScale;
          for(const side of [1, -1]){
            const a = rand() * Math.PI * 2, d = (0.7 + rand() * 1.3) * unit;
            words.push({ x: side * cx, y, z: side * depth, phrase: pick, light,
                         scatterX: Math.cos(a) * d, scatterY: Math.sin(a) * d });
          }
          x += widths[pick] + size / unit * 0.07;
          prev = pick;
        }
      }
    }
  }
  sparkles = [];
  for(let i = 0; i < 110; i++)
    sparkles.push({ x: (rand() * 2 - 1) * 1.25, y: (rand() * 2 - 1) * 1.1,
                    z: rand() * 1.4 - 0.7, tw: rand() * Math.PI * 2 });
}

let bgGradient = null;
function resize(){
  const dpr = Math.min(dprCap, window.devicePixelRatio || 1);
  W = window.innerWidth; H = window.innerHeight;
  canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  unit = Math.min(W * 0.48, H * 0.27);
  bgGradient = ctx.createRadialGradient(W/2, H*0.44, 10, W/2, H*0.44, Math.max(W, H) * 0.75);
  bgGradient.addColorStop(0, "#16060f");
  bgGradient.addColorStop(0.55, "#070207");
  bgGradient.addColorStop(1, "#000000");
  buildWords();
}

let lastFrame = performance.now(), slowFrames = 0;
function draw(now){
  /* Adaptive quality: if the phone struggles, step resolution down. */
  const frameMs = now - lastFrame; lastFrame = now;
  if(frameMs > 26 && dprCap > 1.25){
    if(++slowFrames > 45){ dprCap = Math.max(1.25, dprCap - 0.5); slowFrames = 0; resize(); }
  } else if(slowFrames > 0) slowFrames--;

  const t = ((now - startTime) / 1000) % DURATION;
  let intro, wordsAlpha = 1, sparkleAlpha = 1, finale = 0;
  if(t < INTRO) intro = t / INTRO;
  else if(t < OUTRO_START) intro = 1;
  else if(t < OUTRO_START + OUTRO){
    const p = (t - OUTRO_START) / OUTRO;
    intro = 1 - p; wordsAlpha = 1 - p; sparkleAlpha = 1 - 0.7 * p;
    finale = Math.max(0, (t - FINALE_START) / FINALE_FADE);
  } else {
    intro = 0; wordsAlpha = 0; sparkleAlpha = 0.3;
    finale = Math.min(1, (t - FINALE_START) / FINALE_FADE);
  }
  const ease = 1 - Math.pow(1 - intro, 3);
  const yaw = START_YAW + Math.PI * 2 * t / ROTATION_PERIOD;
  const cos = Math.cos(yaw), sin = Math.sin(yaw);
  const cx = W / 2, cy = H * 0.44;
  const facing = Math.max(0.55, Math.abs(cos));

  ctx.fillStyle = bgGradient; ctx.fillRect(0, 0, W, H);

  if(wordsAlpha > 0){
    const projected = new Array(words.length);
    for(let i = 0; i < words.length; i++){
      const w = words[i];
      const x = w.x * cos + w.z * sin, z = -w.x * sin + w.z * cos;
      const persp = 4.5 / Math.max(0.6, 4.5 - z);
      projected[i] = { w, z, persp,
        sx: cx + (x * unit * persp + w.scatterX * (1 - ease)) * zoom,
        sy: cy + (-w.y * unit * persp + w.scatterY * (1 - ease)) * zoom };
    }
    projected.sort((a, b) => a.z - b.z);
    for(const p of projected){
      const front = Math.min(1, Math.max(0, (p.z + 1) / 2));
      const alpha = (0.2 + 0.8 * front) * p.w.light * (0.1 + 0.9 * ease) * wordsAlpha;
      if(alpha < 0.02) continue;
      const s = sprites[p.w.phrase];
      const dw = s.w * p.persp * zoom * facing, dh = s.h * p.persp * zoom;
      ctx.globalAlpha = Math.min(1, alpha);
      ctx.drawImage(s.c, p.sx - dw / 2, p.sy - dh / 2, dw, dh);
    }
    ctx.globalAlpha = 1;
  }

  ctx.lineWidth = 1.4;
  for(const s of sparkles){
    const x = s.x * cos + s.z * sin, z = -s.x * sin + s.z * cos;
    const persp = 4.5 / Math.max(0.6, 4.5 - z);
    const tw = Math.pow(Math.sin(now / 700 + s.tw) * 0.5 + 0.5, 6);
    const alpha = tw * intro * sparkleAlpha;
    if(alpha < 0.03) continue;
    const px = cx + x * unit * persp * zoom, py = cy - s.y * unit * persp * zoom;
    const len = 4 + 14 * tw;
    ctx.strokeStyle = "rgba(255,236,248," + alpha + ")";
    ctx.beginPath();
    ctx.moveTo(px - len, py); ctx.lineTo(px + len, py);
    ctx.moveTo(px, py - len); ctx.lineTo(px, py + len);
    ctx.stroke();
  }

  if(finale > 0){
    const fe = finale * finale * (3 - 2 * finale);
    const text = "I love you, " + NAME;
    let size = Math.min(W * 0.14, 150);
    ctx.font = "600 " + size + "px -apple-system, system-ui, sans-serif";
    while(ctx.measureText(text).width > W * 0.88 && size > 20){
      size -= 4; ctx.font = "600 " + size + "px -apple-system, system-ui, sans-serif";
    }
    ctx.save();
    ctx.translate(cx, cy); ctx.scale(0.92 + 0.08 * fe, 0.92 + 0.08 * fe);
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillStyle = "rgba(255,170,225," + fe + ")";
    ctx.shadowColor = "rgba(255,120,200,.9)"; ctx.shadowBlur = 26;
    ctx.fillText(text, 0, 0);
    ctx.restore();
  }
  requestAnimationFrame(draw);
}

canvas.addEventListener("wheel", e => {
  e.preventDefault(); zoom = clampZoom(zoom * (e.deltaY < 0 ? 1.1 : 0.9));
}, { passive: false });
let pinchDist = 0, lastTap = 0;
canvas.addEventListener("touchmove", e => {
  if(e.touches.length === 2){
    e.preventDefault();
    const d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX,
                         e.touches[0].clientY - e.touches[1].clientY);
    if(pinchDist) zoom = clampZoom(zoom * d / pinchDist);
    pinchDist = d;
  }
}, { passive: false });
canvas.addEventListener("touchend", e => {
  if(e.touches.length < 2) pinchDist = 0;
  const now = Date.now();
  if(e.changedTouches.length === 1 && now - lastTap < 300) zoom = 1;
  lastTap = now;
});

let resizeTimer = 0;
window.addEventListener("resize", () => {
  clearTimeout(resizeTimer); resizeTimer = setTimeout(resize, 120);
});
resize();
requestAnimationFrame(draw);
