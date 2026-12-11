(() => {
  "use strict";

  const NOTE_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"];

  const STYLE_ENGINES = {
    classical: {
      defaultBpm: 108,
      keys: [
        { name: "C Major", root: 60, scale: [0, 2, 4, 5, 7, 9, 11], minor: false },
        { name: "G Major", root: 67, scale: [0, 2, 4, 5, 7, 9, 11], minor: false },
        { name: "A Minor", root: 57, scale: [0, 2, 3, 5, 7, 8, 11], minor: true },
        { name: "D Minor", root: 62, scale: [0, 2, 3, 5, 7, 8, 11], minor: true },
      ],
      progressionsMajor: [
        [
          { deg: 0, intervals: [0, 4, 7] },
          { deg: 4, intervals: [7, 11, 14] },
          { deg: 5, intervals: [9, 12, 16] },
          { deg: 2, intervals: [4, 7, 11] },
          { deg: 3, intervals: [5, 9, 12] },
          { deg: 0, intervals: [0, 4, 7] },
          { deg: 3, intervals: [5, 9, 12] },
          { deg: 4, intervals: [7, 11, 14, 17] },
        ],
      ],
      progressionsMinor: [
        [
          { deg: 0, intervals: [0, 3, 7] },
          { deg: 3, intervals: [5, 8, 12] },
          { deg: 4, intervals: [7, 11, 14, 17] },
          { deg: 0, intervals: [0, 3, 7] },
          { deg: 5, intervals: [8, 12, 15] },
          { deg: 1, intervals: [2, 5, 8] },
          { deg: 4, intervals: [7, 11, 14] },
          { deg: 0, intervals: [0, 3, 7] },
        ],
      ],
      // Markov transition weights over scale-degree step deltas: [-3,-2,-1,0,+1,+2,+3,+4]
      stepDeltas: [-3, -2, -1, 0, 1, 2, 3, 4],
      stepLogits: [0.2, 0.9, 2.2, 0.5, 2.3, 1.0, 0.3, 0.2],
      durations: [0.5, 0.5, 0.5, 1.0, 0.25, 0.75],
      chordEvery: 4,
    },
    jazz: {
      defaultBpm: 122,
      keys: [
        { name: "C Major", root: 60, scale: [0, 2, 4, 5, 7, 9, 10, 11], minor: false },
        { name: "F Major", root: 65, scale: [0, 2, 4, 5, 7, 9, 10, 11], minor: false },
        { name: "Bb Major", root: 58, scale: [0, 2, 4, 5, 7, 9, 10, 11], minor: false },
        { name: "C Minor", root: 60, scale: [0, 2, 3, 5, 6, 7, 10], minor: true },
      ],
      progressionsMajor: [
        [
          { deg: 1, intervals: [2, 5, 9, 12] },     // ii7
          { deg: 4, intervals: [7, 11, 14, 17] },    // V7
          { deg: 0, intervals: [0, 4, 7, 11] },      // Imaj7
          { deg: 5, intervals: [9, 12, 16, 19] },    // vi7
          { deg: 1, intervals: [2, 5, 9, 12, 16] },  // ii9
          { deg: 4, intervals: [7, 11, 14, 17, 21] },// V13
          { deg: 0, intervals: [0, 4, 7, 11, 14] },  // Imaj9
          { deg: 2, intervals: [4, 7, 11, 14] },     // iii7
        ],
      ],
      progressionsMinor: [
        [
          { deg: 1, intervals: [2, 5, 8, 12] },
          { deg: 4, intervals: [7, 11, 14, 17] },
          { deg: 0, intervals: [0, 3, 7, 10] },
          { deg: 3, intervals: [5, 8, 12, 15] },
        ],
      ],
      stepDeltas: [-4, -3, -2, -1, 0, 1, 2, 3, 4],
      stepLogits: [0.5, 1.1, 1.4, 1.9, 0.4, 2.0, 1.5, 1.2, 0.6],
      durations: [0.75, 0.25, 0.5, 0.5, 0.75, 1.0],
      chordEvery: 3,
    },
    ambient: {
      defaultBpm: 76,
      keys: [
        { name: "D Lydian", root: 62, scale: [0, 2, 4, 6, 7, 9, 11], minor: false },
        { name: "C Major", root: 60, scale: [0, 2, 4, 7, 9, 11], minor: false },
        { name: "A Minor", root: 57, scale: [0, 2, 3, 5, 7, 9, 10], minor: true },
      ],
      progressionsMajor: [
        [
          { deg: 0, intervals: [0, 7, 11, 14] },
          { deg: 3, intervals: [5, 12, 16, 19] },
          { deg: 5, intervals: [9, 16, 19, 23] },
          { deg: 4, intervals: [7, 14, 17, 21] },
        ],
      ],
      progressionsMinor: [
        [
          { deg: 0, intervals: [0, 7, 10, 14] },
          { deg: 5, intervals: [8, 15, 19, 24] },
          { deg: 3, intervals: [5, 12, 15, 19] },
          { deg: 4, intervals: [7, 14, 17, 21] },
        ],
      ],
      stepDeltas: [-3, -2, -1, 0, 1, 2, 3, 5],
      stepLogits: [0.6, 1.2, 1.5, 1.1, 1.6, 1.3, 0.8, 0.7],
      durations: [1.0, 1.5, 2.0, 1.0, 0.5],
      chordEvery: 2,
    },
  };

  // DOM references
  const styleButtons = Array.from(document.querySelectorAll(".seg-btn"));
  const styleSelect = document.getElementById("styleSelect");
  const timbreSelect = document.getElementById("timbreSelect");
  const tempoSlider = document.getElementById("tempoSlider");
  const tempoValue = document.getElementById("tempoValue");
  const lengthSlider = document.getElementById("lengthSlider");
  const lengthValue = document.getElementById("lengthValue");
  const tempSlider = document.getElementById("tempSlider");
  const tempValue = document.getElementById("tempValue");

  const generateBtn = document.getElementById("generateBtn");
  const playBtn = document.getElementById("playBtn");
  const playIcon = document.getElementById("playIcon");
  const playLabel = document.getElementById("playLabel");
  const downloadMidiBtn = document.getElementById("downloadMidiBtn");
  const downloadWavBtn = document.getElementById("downloadWavBtn");

  const statusPill = document.getElementById("statusPill");
  const keyBadge = document.getElementById("keyBadge");
  const nowPlayingText = document.getElementById("nowPlayingText");
  const eventCountMetric = document.getElementById("eventCountMetric");
  const durationMetric = document.getElementById("durationMetric");
  const chordMetric = document.getElementById("chordMetric");
  const progressFill = document.getElementById("progressFill");
  const tokenListEl = document.getElementById("tokenList");
  const canvas = document.getElementById("pianoRollCanvas");
  const ctx = canvas.getContext("2d");

  // Application state
  let currentSequence = [];
  let currentKeyName = "C Major";
  let totalDurationSec = 0;

  let audioCtx = null;
  let activeNodes = [];
  let isPlaying = false;
  let playbackStartTime = 0;
  let rafId = null;

  function midiToName(midi) {
    const octave = Math.floor(midi / 12) - 1;
    const name = NOTE_NAMES[((midi % 12) + 12) % 12];
    return `${name}${octave}`;
  }

  function midiToHz(midi) {
    return 440 * Math.pow(2, (midi - 69) / 12);
  }

  function formatChordLabel(pitches) {
    if (!pitches || pitches.length === 0) return "--";
    if (pitches.length === 1) return midiToName(pitches[0]);
    const rootName = NOTE_NAMES[((pitches[0] % 12) + 12) % 12];
    return `${rootName} (${pitches.length}n)`;
  }

  function sampleLogitsWithTemperature(logits, temperature) {
    const safeTemp = Math.max(0.15, temperature);
    const maxLogit = Math.max(...logits);
    const exps = logits.map((l) => Math.exp((l - maxLogit) / safeTemp));
    const sum = exps.reduce((a, b) => a + b, 0);
    let r = Math.random() * sum;
    for (let i = 0; i < exps.length; i += 1) {
      r -= exps[i];
      if (r <= 0) return i;
    }
    return exps.length - 1;
  }

  function generateSequence() {
    if (isPlaying) {
      stopPlayback();
    }

    const styleKey = styleSelect.value;
    const engine = STYLE_ENGINES[styleKey] || STYLE_ENGINES.classical;
    const bpm = Number(tempoSlider.value);
    const length = Number(lengthSlider.value);
    const temperature = Number(tempSlider.value);
    const secPerBeat = 60 / bpm;

    const chosenKey = engine.keys[Math.floor(Math.random() * engine.keys.length)];
    currentKeyName = chosenKey.name;
    keyBadge.textContent = `Key: ${chosenKey.name}`;

    const progPool = chosenKey.minor ? engine.progressionsMinor : engine.progressionsMajor;
    const progression = progPool[Math.floor(Math.random() * progPool.length)];

    const events = [];
    let currentBeat = 0;
    let scalePos = Math.floor(chosenKey.scale.length / 2) + chosenKey.scale.length; // upper-middle register

    for (let i = 0; i < length; i += 1) {
      const chordObj = progression[Math.floor(i / engine.chordEvery) % progression.length];
      const isChordStep = i % engine.chordEvery === 0;

      // Sample duration weighted by temperature
      const durLogits = engine.durations.map((_, idx) =>
        idx === 0 ? 1.5 : 1.0 + (Math.random() - 0.5) * temperature
      );
      const durBeats = engine.durations[sampleLogitsWithTemperature(durLogits, temperature)];

      // Sample next melodic scale index using Markov step logits + harmonic pull
      const stepIdx = sampleLogitsWithTemperature(engine.stepLogits, temperature);
      scalePos += engine.stepDeltas[stepIdx];

      // Keep melody smoothly bounded within ~2 octaves above root
      const minPos = chosenKey.scale.length;
      const maxPos = chosenKey.scale.length * 3 - 1;
      if (scalePos < minPos) scalePos = minPos + (minPos - scalePos);
      if (scalePos > maxPos) scalePos = maxPos - (scalePos - maxPos);

      const octaveOffset = Math.floor(scalePos / chosenKey.scale.length) * 12;
      const scaleDegree = chosenKey.scale[((scalePos % chosenKey.scale.length) + chosenKey.scale.length) % chosenKey.scale.length];
      let melodyMidi = chosenKey.root - 12 + octaveOffset + scaleDegree;

      // Final cadence resolves cleanly toward tonic
      if (i === length - 1) {
        melodyMidi = chosenKey.root + 12;
      }

      const pitches = [];
      if (isChordStep || i === length - 1) {
        const baseChord = chordObj.intervals.map((iv) => chosenKey.root - 12 + iv);
        for (const cp of baseChord) {
          if (cp >= 42 && cp <= 84) pitches.push(cp);
        }
        if (!pitches.includes(melodyMidi)) {
          pitches.push(melodyMidi);
        }
      } else {
        pitches.push(melodyMidi);
      }

      pitches.sort((a, b) => a - b);
      const uniquePitches = [...new Set(pitches)];

      const startSec = currentBeat * secPerBeat;
      const durSec = durBeats * secPerBeat;
      const tokenLabel = `${uniquePitches.map(midiToName).join(".")}@${durBeats}`;

      events.push({
        index: i,
        pitches: uniquePitches,
        startBeat: currentBeat,
        durBeats,
        startSec,
        durSec,
        velocity: isChordStep ? 78 : 88,
        token: tokenLabel,
        chordLabel: formatChordLabel(uniquePitches),
      });

      currentBeat += durBeats;
    }

    currentSequence = events;
    totalDurationSec = events.length
      ? events[events.length - 1].startSec + events[events.length - 1].durSec
      : 0;

    updateMetricsAndTokens();
    drawPianoRoll(-1);
    nowPlayingText.textContent = `Generated ${events.length} events in ${currentKeyName} (${styleKey.toUpperCase()})`;
  }

  function recomputeTimingsForTempo() {
    if (!currentSequence.length) return;
    const bpm = Number(tempoSlider.value);
    const secPerBeat = 60 / bpm;
    for (const ev of currentSequence) {
      ev.startSec = ev.startBeat * secPerBeat;
      ev.durSec = ev.durBeats * secPerBeat;
    }
    totalDurationSec =
      currentSequence[currentSequence.length - 1].startSec +
      currentSequence[currentSequence.length - 1].durSec;
    durationMetric.textContent = `${totalDurationSec.toFixed(1)}s`;
  }

  function updateMetricsAndTokens() {
    eventCountMetric.textContent = String(currentSequence.length);
    durationMetric.textContent = `${totalDurationSec.toFixed(1)}s`;
    chordMetric.textContent = currentSequence[0] ? currentSequence[0].chordLabel : "--";
    progressFill.style.width = "0%";

    tokenListEl.innerHTML = "";
    const fragment = document.createDocumentFragment();
    currentSequence.forEach((ev, idx) => {
      const chip = document.createElement("span");
      chip.className = "token-chip";
      chip.dataset.idx = String(idx);
      chip.textContent = ev.token;
      fragment.appendChild(chip);
    });
    tokenListEl.appendChild(fragment);
  }

  function getTimbreProfile(timbre) {
    if (timbre === "electric-piano") {
      return {
        attack: 0.015,
        decay: 0.22,
        sustain: 0.45,
        release: 0.26,
        partials: [
          { mult: 1, gain: 0.9, type: "sine" },
          { mult: 2, gain: 0.32, type: "sine" },
          { mult: 3, gain: 0.14, type: "triangle" },
        ],
        filterCutoff: 3200,
      };
    }
    if (timbre === "warm-synth") {
      return {
        attack: 0.045,
        decay: 0.25,
        sustain: 0.65,
        release: 0.36,
        partials: [
          { mult: 1, gain: 0.55, type: "sawtooth" },
          { mult: 1.004, gain: 0.45, type: "triangle" },
          { mult: 0.5, gain: 0.3, type: "sine" },
        ],
        filterCutoff: 1650,
      };
    }
    // grand-piano
    return {
      attack: 0.009,
      decay: 0.18,
      sustain: 0.42,
      release: 0.24,
      partials: [
        { mult: 1, gain: 0.85, type: "triangle" },
        { mult: 2, gain: 0.38, type: "sine" },
        { mult: 3, gain: 0.18, type: "sine" },
        { mult: 4, gain: 0.09, type: "sine" },
      ],
      filterCutoff: 4600,
    };
  }

  function scheduleVoice(ctxAudio, masterNode, freq, startTime, durSec, voiceGain, profile) {
    const noteGain = ctxAudio.createGain();
    const filter = ctxAudio.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(profile.filterCutoff, startTime);

    const peak = voiceGain;
    const sustainLevel = Math.max(0.001, peak * profile.sustain);
    const attackEnd = startTime + profile.attack;
    const decayEnd = Math.min(startTime + durSec, attackEnd + profile.decay);
    const releaseStart = Math.max(attackEnd, startTime + durSec);
    const stopTime = releaseStart + profile.release;

    noteGain.gain.setValueAtTime(0.0001, startTime);
    noteGain.gain.linearRampToValueAtTime(peak, attackEnd);
    noteGain.gain.exponentialRampToValueAtTime(sustainLevel, Math.max(attackEnd + 0.01, decayEnd));
    noteGain.gain.setValueAtTime(sustainLevel, releaseStart);
    noteGain.gain.exponentialRampToValueAtTime(0.0001, stopTime);

    filter.connect(noteGain);
    noteGain.connect(masterNode);

    profile.partials.forEach((p) => {
      const osc = ctxAudio.createOscillator();
      const partialGain = ctxAudio.createGain();
      osc.type = p.type;
      osc.frequency.setValueAtTime(freq * p.mult, startTime);
      partialGain.gain.setValueAtTime(p.gain, startTime);

      osc.connect(partialGain);
      partialGain.connect(filter);
      osc.start(startTime);
      osc.stop(stopTime + 0.03);
      activeNodes.push(osc);
    });
  }

  function startPlayback() {
    if (!currentSequence.length) return;
    if (isPlaying) {
      stopPlayback();
      return;
    }

    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      nowPlayingText.textContent = "Web Audio API is unavailable in this browser.";
      return;
    }

    if (!audioCtx) {
      audioCtx = new AudioContextClass();
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume();
    }

    const compressor = audioCtx.createDynamicsCompressor();
    const masterGain = audioCtx.createGain();
    masterGain.gain.value = 0.72;
    compressor.connect(masterGain);
    masterGain.connect(audioCtx.destination);

    const profile = getTimbreProfile(timbreSelect.value);
    const leadIn = 0.06;
    playbackStartTime = audioCtx.currentTime + leadIn;

    currentSequence.forEach((ev) => {
      const voiceGain = 0.28 / Math.sqrt(ev.pitches.length);
      ev.pitches.forEach((midi) => {
        scheduleVoice(
          audioCtx,
          compressor,
          midiToHz(midi),
          playbackStartTime + ev.startSec,
          ev.durSec,
          voiceGain,
          profile
        );
      });
    });

    isPlaying = true;
    playBtn.classList.add("is-stop");
    playIcon.innerHTML = "&#9632;";
    playLabel.textContent = "Stop";
    statusPill.textContent = "Playing";
    statusPill.classList.add("is-playing");
    nowPlayingText.textContent = `Playing ${timbreSelect.options[timbreSelect.selectedIndex].text} in ${currentKeyName}`;

    const tick = () => {
      if (!isPlaying || !audioCtx) return;
      const elapsed = audioCtx.currentTime - playbackStartTime;
      if (elapsed >= totalDurationSec + 0.35) {
        stopPlayback();
        return;
      }
      const clampedElapsed = Math.max(0, elapsed);
      const pct = totalDurationSec > 0 ? Math.min(100, (clampedElapsed / totalDurationSec) * 100) : 0;
      progressFill.style.width = `${pct.toFixed(1)}%`;

      let activeIdx = -1;
      for (let i = 0; i < currentSequence.length; i += 1) {
        const ev = currentSequence[i];
        if (clampedElapsed >= ev.startSec && clampedElapsed <= ev.startSec + ev.durSec) {
          activeIdx = i;
          break;
        }
      }

      if (activeIdx >= 0) {
        chordMetric.textContent = currentSequence[activeIdx].chordLabel;
        highlightActiveToken(activeIdx);
      }

      drawPianoRoll(clampedElapsed);
      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
  }

  function highlightActiveToken(activeIdx) {
    const chips = tokenListEl.querySelectorAll(".token-chip");
    chips.forEach((chip, idx) => {
      if (idx === activeIdx) {
        if (!chip.classList.contains("active")) {
          chip.classList.add("active");
          chip.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "center" });
        }
      } else {
        chip.classList.remove("active");
      }
    });
  }

  function stopPlayback() {
    isPlaying = false;
    if (rafId !== null) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }

    activeNodes.forEach((node) => {
      try {
        node.stop();
        node.disconnect();
      } catch (_) {
        // Ignore nodes already stopped
      }
    });
    activeNodes = [];

    playBtn.classList.remove("is-stop");
    playIcon.innerHTML = "&#9654;";
    playLabel.textContent = "Play";
    statusPill.textContent = "Ready";
    statusPill.classList.remove("is-playing");
    progressFill.style.width = "0%";
    highlightActiveToken(-1);
    drawPianoRoll(-1);
    nowPlayingText.textContent = `Ready • ${currentSequence.length} events in ${currentKeyName}`;
  }

  function drawPianoRoll(playheadSec) {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(300, Math.floor(rect.width));
    const height = Math.max(200, Math.floor(rect.height));

    if (canvas.width !== width * dpr || canvas.height !== height * dpr) {
      canvas.width = width * dpr;
      canvas.height = height * dpr;
    }

    ctx.save();
    ctx.scale(dpr, dpr);

    // Background
    ctx.fillStyle = "#080c14";
    ctx.fillRect(0, 0, width, height);

    const keySidebarW = 46;
    const rollW = width - keySidebarW;

    let minPitch = 48;
    let maxPitch = 84;
    if (currentSequence.length) {
      const allPitches = currentSequence.flatMap((e) => e.pitches);
      minPitch = Math.min(...allPitches) - 2;
      maxPitch = Math.max(...allPitches) + 2;
    }
    const pitchSpan = Math.max(16, maxPitch - minPitch + 1);
    const rowH = height / pitchSpan;

    // Horizontal pitch rows & piano key labels
    for (let p = minPitch; p <= maxPitch; p += 1) {
      const y = height - (p - minPitch + 1) * rowH;
      const semitone = ((p % 12) + 12) % 12;
      const isBlack = [1, 3, 6, 8, 10].includes(semitone);

      ctx.fillStyle = isBlack ? "rgba(15, 23, 42, 0.72)" : "rgba(30, 41, 59, 0.25)";
      ctx.fillRect(keySidebarW, y, rollW, rowH);

      ctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
      ctx.beginPath();
      ctx.moveTo(keySidebarW, y);
      ctx.lineTo(width, y);
      ctx.stroke();

      // Sidebar piano key
      ctx.fillStyle = isBlack ? "#0f172a" : "#1e293b";
      ctx.fillRect(0, y, keySidebarW - 2, Math.max(1, rowH - 1));
      if (semitone === 0 || rowH >= 12) {
        ctx.fillStyle = semitone === 0 ? "#38bdf8" : "#94a3b8";
        ctx.font = "600 10px Inter, system-ui, sans-serif";
        ctx.textAlign = "left";
        ctx.textBaseline = "middle";
        ctx.fillText(midiToName(p), 6, y + rowH / 2);
      }
    }

    // Vertical beat grid
    const totalBeats = currentSequence.length
      ? currentSequence[currentSequence.length - 1].startBeat +
        currentSequence[currentSequence.length - 1].durBeats
      : 16;

    for (let b = 0; b <= Math.ceil(totalBeats); b += 1) {
      const x = keySidebarW + (b / totalBeats) * rollW;
      ctx.strokeStyle = b % 4 === 0 ? "rgba(148, 163, 184, 0.2)" : "rgba(148, 163, 184, 0.07)";
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.stroke();
    }

    // Note & chord rectangles
    currentSequence.forEach((ev) => {
      const x = keySidebarW + (ev.startBeat / totalBeats) * rollW;
      const w = Math.max(4, (ev.durBeats / totalBeats) * rollW - 2);
      const isActive =
        playheadSec >= 0 &&
        playheadSec >= ev.startSec &&
        playheadSec <= ev.startSec + ev.durSec;

      ev.pitches.forEach((p, idx) => {
        const y = height - (p - minPitch + 1) * rowH + 1;
        const h = Math.max(4, rowH - 2);

        if (isActive) {
          ctx.shadowColor = "rgba(56, 189, 248, 0.85)";
          ctx.shadowBlur = 12;
          ctx.fillStyle = "#f8fafc";
        } else {
          ctx.shadowBlur = 0;
          const isChordBase = ev.pitches.length > 1 && idx < ev.pitches.length - 1;
          ctx.fillStyle = isChordBase ? "#818cf8" : "#38bdf8";
        }

        ctx.beginPath();
        const radius = Math.min(4, h / 2, w / 2);
        ctx.roundRect(x, y, w, h, radius);
        ctx.fill();
      });
    });
    ctx.shadowBlur = 0;

    // Playhead line
    if (playheadSec >= 0 && totalDurationSec > 0) {
      const progress = Math.min(1, playheadSec / totalDurationSec);
      const px = keySidebarW + progress * rollW;
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(px, 0);
      ctx.lineTo(px, height);
      ctx.stroke();
      ctx.lineWidth = 1;
    }

    ctx.restore();
  }

  // Pure JS Binary Standard MIDI File (.mid) encoder (Format 0, 480 PPQN)
  function encodeVarLen(value) {
    let v = value >>> 0;
    const bytes = [v & 0x7f];
    while ((v >>= 7) > 0) {
      bytes.unshift((v & 0x7f) | 0x80);
    }
    return bytes;
  }

  function exportMidi() {
    if (!currentSequence.length) return;
    const PPQN = 480;
    const bpm = Number(tempoSlider.value);
    const mpqn = Math.round(60000000 / bpm);

    const midiMessages = [];
    currentSequence.forEach((ev) => {
      const startTick = Math.round(ev.startBeat * PPQN);
      const endTick = Math.max(startTick + 30, Math.round((ev.startBeat + ev.durBeats) * PPQN));
      ev.pitches.forEach((pitch) => {
        const clamped = Math.max(0, Math.min(127, pitch));
        midiMessages.push({ tick: startTick, status: 0x90, d1: clamped, d2: ev.velocity });
        midiMessages.push({ tick: endTick, status: 0x80, d1: clamped, d2: 0 });
      });
    });

    // Sort chronologically; Note Off before Note On at identical ticks
    midiMessages.sort((a, b) => a.tick - b.tick || a.status - b.status);

    const trackBytes = [];
    // Tempo Meta Event (delta=0)
    trackBytes.push(0x00, 0xff, 0x51, 0x03, (mpqn >> 16) & 0xff, (mpqn >> 8) & 0xff, mpqn & 0xff);
    // Program Change (Acoustic Grand / Electric / Pad)
    const programMap = { "grand-piano": 0, "electric-piano": 4, "warm-synth": 89 };
    const program = programMap[timbreSelect.value] ?? 0;
    trackBytes.push(0x00, 0xc0, program);

    let lastTick = 0;
    midiMessages.forEach((msg) => {
      const delta = Math.max(0, msg.tick - lastTick);
      lastTick = msg.tick;
      trackBytes.push(...encodeVarLen(delta), msg.status, msg.d1, msg.d2);
    });

    // End of Track meta event
    trackBytes.push(0x00, 0xff, 0x2f, 0x00);

    const headerBytes = [
      0x4d, 0x54, 0x68, 0x64, // "MThd"
      0x00, 0x00, 0x00, 0x06, // header size = 6
      0x00, 0x00,             // format 0
      0x00, 0x01,             // 1 track
      (PPQN >> 8) & 0xff, PPQN & 0xff,
    ];

    const trackLen = trackBytes.length;
    const trackHeader = [
      0x4d, 0x54, 0x72, 0x6b, // "MTrk"
      (trackLen >> 24) & 0xff,
      (trackLen >> 16) & 0xff,
      (trackLen >> 8) & 0xff,
      trackLen & 0xff,
    ];

    const fileBytes = new Uint8Array([...headerBytes, ...trackHeader, ...trackBytes]);
    const blob = new Blob([fileBytes], { type: "audio/midi" });
    triggerDownload(blob, `ai_music_${styleSelect.value}.mid`);
  }

  // Pure JS Offline 16-bit PCM WAV Renderer (44.1 kHz)
  function exportWav() {
    if (!currentSequence.length) return;
    const sampleRate = 44100;
    const profile = getTimbreProfile(timbreSelect.value);
    const totalSec = totalDurationSec + profile.release + 0.25;
    const totalSamples = Math.ceil(totalSec * sampleRate);
    const mix = new Float32Array(totalSamples);

    currentSequence.forEach((ev) => {
      const startSample = Math.floor(ev.startSec * sampleRate);
      const voiceAmp = 0.26 / Math.sqrt(ev.pitches.length);

      ev.pitches.forEach((midi) => {
        const freq = midiToHz(midi);
        const noteDur = ev.durSec;
        const noteTotal = noteDur + profile.release;
        const nSamples = Math.floor(noteTotal * sampleRate);

        const atkN = Math.max(1, Math.floor(profile.attack * sampleRate));
        const decN = Math.max(1, Math.floor(profile.decay * sampleRate));
        const relStartN = Math.floor(noteDur * sampleRate);

        for (let i = 0; i < nSamples; i += 1) {
          const idx = startSample + i;
          if (idx >= totalSamples) break;
          const t = i / sampleRate;

          let env;
          if (i < atkN) {
            env = i / atkN;
          } else if (i < atkN + decN && i < relStartN) {
            const frac = (i - atkN) / decN;
            env = 1.0 - (1.0 - profile.sustain) * frac;
          } else if (i < relStartN) {
            env = profile.sustain * Math.exp(-0.8 * (t - profile.attack));
          } else {
            const relFrac = Math.min(1, (i - relStartN) / Math.max(1, nSamples - relStartN));
            env = profile.sustain * (1 - relFrac);
          }

          let sampleVal = 0;
          for (let pIdx = 0; pIdx < profile.partials.length; pIdx += 1) {
            const part = profile.partials[pIdx];
            const phase = 2 * Math.PI * freq * part.mult * t;
            const damp = Math.exp(-(1.2 + pIdx * 1.1) * t);
            sampleVal += part.gain * damp * Math.sin(phase);
          }
          mix[idx] += sampleVal * env * voiceAmp;
        }
      });
    });

    // Normalize safely
    let peak = 0;
    for (let i = 0; i < mix.length; i += 1) {
      const abs = Math.abs(mix[i]);
      if (abs > peak) peak = abs;
    }
    const norm = peak > 1e-6 ? 0.88 / peak : 1.0;

    const dataBytes = mix.length * 2;
    const buffer = new ArrayBuffer(44 + dataBytes);
    const view = new DataView(buffer);

    const writeStr = (offset, str) => {
      for (let i = 0; i < str.length; i += 1) {
        view.setUint8(offset + i, str.charCodeAt(i));
      }
    };

    writeStr(0, "RIFF");
    view.setUint32(4, 36 + dataBytes, true);
    writeStr(8, "WAVE");
    writeStr(12, "fmt ");
    view.setUint32(16, 16, true);       // PCM subchunk size
    view.setUint16(20, 1, true);        // PCM format
    view.setUint16(22, 1, true);        // Mono
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);        // Block align
    view.setUint16(34, 16, true);       // Bits per sample
    writeStr(36, "data");
    view.setUint32(40, dataBytes, true);

    let offset = 44;
    for (let i = 0; i < mix.length; i += 1) {
      const s = Math.max(-1, Math.min(1, mix[i] * norm));
      view.setInt16(offset, s < 0 ? s * 32768 : s * 32767, true);
      offset += 2;
    }

    const blob = new Blob([buffer], { type: "audio/wav" });
    triggerDownload(blob, `ai_music_${styleSelect.value}.wav`);
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  // Event bindings
  styleButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      styleButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const chosenStyle = btn.dataset.style;
      styleSelect.value = chosenStyle;

      const defaultBpm = STYLE_ENGINES[chosenStyle].defaultBpm;
      tempoSlider.value = String(defaultBpm);
      tempoValue.textContent = `${defaultBpm} BPM`;
      generateSequence();
    });
  });

  tempoSlider.addEventListener("input", () => {
    tempoValue.textContent = `${tempoSlider.value} BPM`;
    if (isPlaying) stopPlayback();
    recomputeTimingsForTempo();
  });

  lengthSlider.addEventListener("input", () => {
    lengthValue.textContent = `${lengthSlider.value} notes`;
  });

  tempSlider.addEventListener("input", () => {
    tempValue.textContent = Number(tempSlider.value).toFixed(2);
  });

  generateBtn.addEventListener("click", generateSequence);
  playBtn.addEventListener("click", startPlayback);
  downloadMidiBtn.addEventListener("click", exportMidi);
  downloadWavBtn.addEventListener("click", exportWav);

  window.addEventListener("resize", () => {
    drawPianoRoll(isPlaying && audioCtx ? audioCtx.currentTime - playbackStartTime : -1);
  });

  // Initial generation on load
  generateSequence();
})();
