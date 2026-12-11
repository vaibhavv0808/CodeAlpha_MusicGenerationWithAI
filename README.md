# CodeAlpha_MusicGenerationWithAI

**Music Generation with AI** — built by **Vaibhav Verma** for the **CodeAlpha Artificial Intelligence Internship (Task 3)**.

This repository combines two complete, end-to-end implementations of symbolic AI music generation:
1. **Core PyTorch Deep Learning Pipeline (`music21` + `PyTorch LSTM`)** that builds a multi-key Classical & Jazz MIDI dataset, trains a 2-layer LSTM sequence model, and generates playable `.mid` and `.wav` compositions in pure Python.
2. **Live Browser AI Music Studio (`HTML5 + CSS3 + Vanilla JS`)** deployed on GitHub Pages with real-time Web Audio API ADSR synthesis, an animated Piano Roll `<canvas>` visualizer, and offline binary `.mid` and `.wav` exports.

---

## Live Demo

- **Live AI Music Studio (GitHub Pages):** [https://vaibhavv0808.github.io/CodeAlpha_MusicGenerationWithAI/](https://vaibhavv0808.github.io/CodeAlpha_MusicGenerationWithAI/)

---

## Project Architecture

```
CodeAlpha_MusicGenerationWithAI/
├── create_dataset.py       # Generates 20 starter Classical & Jazz MIDI files in data/midi/
├── preprocess.py           # Parses MIDI files with music21 -> quantized tokens & sequences
├── model.py                # PyTorch MusicLSTM (Embedding -> 2-Layer LSTM + Dropout -> Linear)
├── train.py                # Trains MusicLSTM with CrossEntropyLoss & Adam -> models/music_lstm.pt
├── generate.py             # Temperature sampling -> output/generated_music.mid & .wav
├── requirements.txt        # music21, torch, numpy
├── index.html              # Browser AI Music Studio UI
├── style.css               # Dark studio-themed responsive styling
├── script.js               # Markov + harmonic engine, Web Audio ADSR, Piano Roll, MIDI/WAV export
├── data/
│   └── midi/               # Starter Classical & Jazz MIDI dataset (plus any custom .mid files)
├── models/                 # Saved PyTorch checkpoint (music_lstm.pt)
└── output/                 # Generated MIDI and WAV tracks
```

---

## Deep Learning Pipeline (`music21` -> PyTorch LSTM -> MIDI/WAV)

1. **Dataset Creation (`create_dataset.py`)**
   - Uses `music21` to compose 20 structured MIDI files across **Classical** (arpeggios, 3/4 waltzes, Alberti bass) and **Jazz** (`ii-V-I` 7th/9th voicings, swing turnarounds, blues/pentatonic motifs) in multiple keys.
   - You can also drop any custom `.mid` / `.midi` files directly into `data/midi/`.
2. **Preprocessing (`preprocess.py`)**
   - Parses notes and chords into canonical `<pitch_or_chord>@<duration>` tokens, constructs `note_to_int` and `int_to_note` vocabulary mappings, creates fixed-length training sequences, and writes `data/processed_data.pkl`.
3. **Neural Network (`model.py` & `train.py`)**
   - `MusicLSTM`: `nn.Embedding` -> 2-layer `nn.LSTM` with dropout -> `nn.Linear` output logits.
   - Trained using `CrossEntropyLoss`, `Adam`, and gradient clipping; saves weights and vocabulary to `models/music_lstm.pt`.
4. **Generation & Audio Synthesis (`generate.py`)**
   - Autoregressive temperature-controlled sampling (`--length`, `--temperature`, `--style classical|jazz`).
   - Exports a valid MIDI track (`output/generated_music.mid`) via `music21` and renders a 44.1 kHz 16-bit PCM audio file (`output/generated_music.wav`) using a pure-Python NumPy + `wave` harmonic piano synthesizer with ADSR envelopes (zero FluidSynth dependency).

---

## Live Browser AI Music Studio Features

- **No backend or API keys required** — runs 100% client-side in desktop and mobile browsers.
- **Styles:** Classical, Jazz, Ambient (probabilistic Markov + chord-progression harmonic engine).
- **Instrument Timbres:** Grand Piano, Electric Piano, Warm Synth via Web Audio API ADSR envelopes.
- **Interactive Controls:** Tempo (BPM), Sequence Length (notes), and Creativity / Temperature sliders.
- **Animated Piano Roll Visualizer:** Real-time `<canvas>` note/chord blocks, active-note glow, and playhead tracking.
- **Instant Exports:** Pure-JavaScript binary Standard MIDI File (`.mid`) encoder and offline 16-bit PCM `.wav` renderer.

---

## Local Setup & Run Commands

```bash
# 1. Clone the repository
git clone https://github.com/vaibhavv0808/CodeAlpha_MusicGenerationWithAI.git
cd CodeAlpha_MusicGenerationWithAI

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate starter MIDI dataset (20 Classical & Jazz files)
python create_dataset.py

# 5. Preprocess MIDI files into training sequences
python preprocess.py

# 6. Train the PyTorch LSTM model
python train.py --epochs 20 --batch_size 32 --lr 0.003

# 7. Generate new MIDI and WAV music
python generate.py --length 80 --temperature 0.9 --style classical
```

To open the browser studio locally, open `index.html` directly or serve it with `python -m http.server 8000`.

---

**Author:** Vaibhav Verma  
**Internship:** CodeAlpha Artificial Intelligence Internship (Task 3)
