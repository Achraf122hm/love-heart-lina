"use strict";
/* Angel — Massive Attack, Spotify-style card.
   The audio stream loads lazily on the first tap, so the page itself
   stays light. Playback stays inside the page. */
(function(){
  const player = document.getElementById("player");
  const playBtn = document.getElementById("playBtn");
  const fill = document.getElementById("fill");
  const cur = document.getElementById("cur");
  const hint = document.getElementById("tapHint");
  const slot = document.getElementById("yt");
  const START_AT = 135, TOTAL = 379; /* 2:15 "love you, love you, love you" */
  let musicOn = false, startedAt = 0, timer = 0;

  const fmt = s => Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0");

  function tick(){
    if(!musicOn) return;
    const t = Math.min(TOTAL, START_AT + (performance.now() - startedAt) / 1000);
    fill.style.width = (t / TOTAL * 100) + "%";
    cur.textContent = fmt(t);
    if(t >= TOTAL) stopMusic();
  }
  function startMusic(){
    if(musicOn) return;
    slot.innerHTML =
      '<iframe width="1" height="1" allow="autoplay" title="Angel" ' +
      'src="https://www.youtube-nocookie.com/embed/HLrqNhgdiC0?autoplay=1&start=' +
      START_AT + '&rel=0"></iframe>';
    musicOn = true; startedAt = performance.now();
    playBtn.textContent = "❚❚";
    player.classList.add("playing");
    hint.style.opacity = "0";
    if(typeof startTime !== "undefined") startTime = performance.now();
    clearInterval(timer); timer = setInterval(tick, 500); tick();
  }
  function stopMusic(){
    slot.innerHTML = "";
    musicOn = false;
    playBtn.textContent = "▶";
    player.classList.remove("playing");
    clearInterval(timer);
  }

  player.addEventListener("pointerdown", e => e.stopPropagation());
  player.addEventListener("click", e => {
    e.stopPropagation();
    musicOn ? stopMusic() : startMusic();
  });
  /* First tap anywhere starts the song (browsers block sound autoplay). */
  document.addEventListener("pointerdown", function unlock(){
    document.removeEventListener("pointerdown", unlock);
    if(!musicOn) startMusic();
  });
})();
