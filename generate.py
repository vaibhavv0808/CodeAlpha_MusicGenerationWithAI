"""
Music generation & pure-Python audio synthesis script for CodeAlpha_MusicGenerationWithAI.

Loads the trained MusicLSTM checkpoint, generates a new note/chord sequence using
temperature-controlled sampling, exports a valid MIDI file via music21, and renders
a playable WAV file using NumPy + wave with an ADSR piano-style harmonic synth.
"""

from __future__ import annotations

import argparse
import random
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from model import MusicLSTM  # configures Windows DLL paths before torch loads
import torch
from music21 import chord, instrument, note, stream, tempo


SAMPLE_RATE = 44100


def sample_with_temperature(logits: torch.Tensor, temperature: float) -> int:
    """Sample the next token index from logits using temperature scaling."""
    safe_temp = max(float(temperature), 1e-4)
    scaled = logits / safe_temp
    probs = torch.softmax(scaled, dim=-1)
    return int(torch.multinomial(probs, num_samples=1).item())


def choose_seed_sequence(
    style_sequences: Dict[str, List[List[int]]],
    style: str,
    vocab_size: int,
    sequence_length: int,
    rng: random.Random,
) -> List[int]:
    """Pick a starting seed sequence matching the requested style when available."""
    candidates = style_sequences.get(style) or style_sequences.get("all") or []
    if candidates:
        return list(rng.choice(candidates))
    return [rng.randrange(vocab_size) for _ in range(sequence_length)]


def generate_token_sequence(
    checkpoint: Dict[str, object],
    length: int = 80,
    temperature: float = 0.9,
    style: str = "classical",
    seed: Optional[int] = None,
) -> List[str]:
    """Autoregressively sample a sequence of note/chord tokens from MusicLSTM."""
    rng = random.Random(seed)
    if seed is not None:
        torch.manual_seed(seed)

    vocab_size = int(checkpoint["vocab_size"])
    sequence_length = int(checkpoint["sequence_length"])
    int_to_note: Dict[int, str] = checkpoint["int_to_note"]  # type: ignore[assignment]
    style_sequences: Dict[str, List[List[int]]] = checkpoint.get("style_sequences", {})  # type: ignore[assignment]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = MusicLSTM(
        vocab_size=vocab_size,
        embed_dim=int(checkpoint["embed_dim"]),
        hidden_dim=int(checkpoint["hidden_dim"]),
        num_layers=int(checkpoint["num_layers"]),
        dropout=float(checkpoint["dropout"]),
    ).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])  # type: ignore[arg-type]
    model.eval()

    pattern = choose_seed_sequence(
        style_sequences=style_sequences,
        style=style,
        vocab_size=vocab_size,
        sequence_length=sequence_length,
        rng=rng,
    )

    generated_tokens: List[str] = []
    with torch.no_grad():
        for _ in range(length):
            input_tensor = torch.tensor([pattern], dtype=torch.long, device=device)
            logits, _ = model(input_tensor)
            next_idx = sample_with_temperature(logits[0], temperature)
            generated_tokens.append(int_to_note[next_idx])
            pattern = pattern[1:] + [next_idx]

    return generated_tokens


def parse_token_to_element(token: str) -> Tuple[List[int], float]:
    """Decode '<pitch_or_chord>@<duration>' into (midi_pitches, duration_ql)."""
    if "@" in token:
        pitch_part, dur_str = token.rsplit("@", 1)
        duration_ql = float(dur_str)
    else:
        pitch_part = token
        duration_ql = 0.5

    midi_pitches: List[int] = []
    for p_str in pitch_part.split("."):
        try:
            midi_pitches.append(int(note.Note(p_str).pitch.midi))
        except Exception:
            if p_str.isdigit():
                midi_pitches.append(int(p_str))

    if not midi_pitches:
        midi_pitches = [60]
    return midi_pitches, duration_ql


def tokens_to_midi_stream(
    tokens: List[str],
    bpm: int,
) -> Tuple[stream.Stream, List[Tuple[List[int], float, float]]]:
    """Build a music21 Stream and an event timeline [(pitches, start_sec, dur_sec)]."""
    midi_stream = stream.Stream()
    midi_stream.append(instrument.Piano())
    midi_stream.append(tempo.MetronomeMark(number=bpm))

    sec_per_ql = 60.0 / float(bpm)
    current_ql = 0.0
    events: List[Tuple[List[int], float, float]] = []

    for tok in tokens:
        pitches, dur_ql = parse_token_to_element(tok)
        if len(pitches) == 1:
            n = note.Note(pitches[0], quarterLength=dur_ql)
            n.volume.velocity = 84
            midi_stream.append(n)
        else:
            c = chord.Chord(pitches, quarterLength=dur_ql)
            c.volume.velocity = 78
            midi_stream.append(c)

        events.append((pitches, current_ql * sec_per_ql, dur_ql * sec_per_ql))
        current_ql += dur_ql

    return midi_stream, events


def midi_to_hz(midi_note: int) -> float:
    """Convert a MIDI pitch number to frequency in Hz."""
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def synthesize_piano_note(
    freq_hz: float,
    duration_sec: float,
    sample_rate: int = SAMPLE_RATE,
    amplitude: float = 0.25,
) -> np.ndarray:
    """Synthesize one piano-like harmonic note with an ADSR + natural decay envelope."""
    release_sec = 0.20
    total_sec = max(duration_sec + release_sec, 0.08)
    num_samples = int(total_sec * sample_rate)
    t = np.linspace(0.0, total_sec, num_samples, endpoint=False, dtype=np.float64)

    # Harmonic overtone series with gentle brightness rolloff
    harmonics = (
        (1.0, 1.00, 1.6),
        (2.0, 0.45, 2.4),
        (3.0, 0.24, 3.4),
        (4.0, 0.12, 4.6),
        (5.0, 0.06, 6.0),
    )
    wave_sum = np.zeros(num_samples, dtype=np.float64)
    for mult, gain, damp in harmonics:
        partial_freq = freq_hz * mult
        if partial_freq >= sample_rate * 0.45:
            continue
        wave_sum += gain * np.exp(-damp * t) * np.sin(2.0 * np.pi * partial_freq * t)

    # ADSR envelope
    attack_n = max(1, int(0.012 * sample_rate))
    decay_n = max(1, int(0.14 * sample_rate))
    release_n = max(1, int(release_sec * sample_rate))
    sustain_level = 0.58

    env = np.full(num_samples, sustain_level, dtype=np.float64)
    a_end = min(attack_n, num_samples)
    env[:a_end] = np.linspace(0.0, 1.0, a_end, endpoint=False)

    d_start = a_end
    d_end = min(d_start + decay_n, num_samples)
    if d_end > d_start:
        env[d_start:d_end] = np.linspace(1.0, sustain_level, d_end - d_start, endpoint=False)

    r_start = max(d_end, num_samples - release_n)
    if num_samples > r_start:
        start_val = env[r_start - 1] if r_start > 0 else sustain_level
        env[r_start:] = np.linspace(start_val, 0.0, num_samples - r_start, endpoint=True)

    return wave_sum * env * amplitude


def render_events_to_wav(
    events: List[Tuple[List[int], float, float]],
    output_wav: Path,
    sample_rate: int = SAMPLE_RATE,
) -> None:
    """Mix note/chord events into a normalized 16-bit PCM WAV file."""
    if not events:
        raise ValueError("Cannot render empty event sequence to WAV.")

    total_sec = max(start + dur + 0.35 for _, start, dur in events)
    mix_buffer = np.zeros(int(total_sec * sample_rate) + 1, dtype=np.float64)

    for pitches, start_sec, dur_sec in events:
        start_idx = int(start_sec * sample_rate)
        per_voice_amp = 0.24 / max(1.0, np.sqrt(len(pitches)))
        for midi_pitch in pitches:
            note_audio = synthesize_piano_note(
                freq_hz=midi_to_hz(midi_pitch),
                duration_sec=dur_sec,
                sample_rate=sample_rate,
                amplitude=per_voice_amp,
            )
            end_idx = start_idx + len(note_audio)
            if end_idx > len(mix_buffer):
                extra = end_idx - len(mix_buffer)
                mix_buffer = np.pad(mix_buffer, (0, extra), mode="constant")
            mix_buffer[start_idx:end_idx] += note_audio

    peak = float(np.max(np.abs(mix_buffer)))
    if peak > 1e-8:
        mix_buffer = (mix_buffer / peak) * 0.88

    pcm_int16 = np.clip(mix_buffer * 32767.0, -32768, 32767).astype(np.int16)

    output_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_int16.tobytes())


def main() -> None:
    """CLI entry point for generating MIDI and WAV music from MusicLSTM."""
    parser = argparse.ArgumentParser(
        description="Generate MIDI and WAV music using the trained MusicLSTM model."
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/music_lstm.pt"),
        help="Path to trained PyTorch checkpoint.",
    )
    parser.add_argument(
        "--length",
        type=int,
        default=80,
        help="Number of note/chord tokens to generate.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.9,
        help="Sampling temperature (lower=conservative, higher=creative).",
    )
    parser.add_argument(
        "--style",
        type=str,
        default="classical",
        choices=["classical", "jazz"],
        help="Musical style for seed selection and default tempo.",
    )
    parser.add_argument(
        "--bpm",
        type=int,
        default=None,
        help="Playback tempo in BPM (defaults to 108 for classical, 120 for jazz).",
    )
    parser.add_argument(
        "--output_mid",
        type=Path,
        default=Path("output/generated_music.mid"),
        help="Output MIDI file path.",
    )
    parser.add_argument(
        "--output_wav",
        type=Path,
        default=Path("output/generated_music.wav"),
        help="Output WAV audio file path.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible generation.",
    )
    args = parser.parse_args()

    if not args.model.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found at '{args.model}'. Run train.py first."
        )

    checkpoint = torch.load(args.model, map_location="cpu", weights_only=False)
    bpm = args.bpm if args.bpm is not None else (120 if args.style == "jazz" else 108)

    tokens = generate_token_sequence(
        checkpoint=checkpoint,
        length=args.length,
        temperature=args.temperature,
        style=args.style,
        seed=args.seed,
    )
    midi_stream, events = tokens_to_midi_stream(tokens, bpm=bpm)

    args.output_mid.parent.mkdir(parents=True, exist_ok=True)
    midi_stream.write("midi", fp=str(args.output_mid))
    render_events_to_wav(events, args.output_wav)

    duration_sec = events[-1][1] + events[-1][2] if events else 0.0
    print(f"Generated {len(tokens)} musical events ({duration_sec:.1f}s @ {bpm} BPM, style={args.style})")
    print(f"MIDI saved to: {args.output_mid}")
    print(f"WAV  saved to: {args.output_wav}")


if __name__ == "__main__":
    main()
