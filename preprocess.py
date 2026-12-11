"""
MIDI preprocessing script for CodeAlpha_MusicGenerationWithAI.

Parses all .mid/.midi files in data/midi/ using music21, extracts notes and
chords into quantized pitch+duration tokens, creates fixed-length input/target
sequences, and saves vocabulary mappings and arrays to data/processed_data.pkl.
"""

from __future__ import annotations

import argparse
import pickle
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from music21 import chord, converter, note


ALLOWED_DURATIONS = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0)


def quantize_duration(duration_ql: float) -> float:
    """Snap a quarterLength duration to the nearest canonical grid value."""
    clamped = max(0.25, min(2.0, float(duration_ql)))
    return min(ALLOWED_DURATIONS, key=lambda d: abs(d - clamped))


def element_to_token(element: note.Note | chord.Chord) -> str:
    """Convert a music21 Note or Chord into a canonical '<pitch_or_chord>@<dur>' token."""
    dur = quantize_duration(element.quarterLength)
    if isinstance(element, note.Note):
        pitch_repr = element.pitch.nameWithOctave
    elif isinstance(element, chord.Chord):
        ordered = sorted(element.pitches, key=lambda p: p.midi)
        # Deduplicate octave-identical pitches while preserving sorted order
        seen = []
        for p in ordered:
            name = p.nameWithOctave
            if name not in seen:
                seen.append(name)
        pitch_repr = ".".join(seen)
    else:
        raise TypeError(f"Unsupported music21 element: {type(element)}")
    return f"{pitch_repr}@{dur:g}"


def parse_midi_tokens(midi_path: Path) -> List[str]:
    """Parse a single MIDI file into an ordered list of note/chord tokens."""
    score = converter.parse(str(midi_path))
    flat_elements = score.flatten().notes

    # Group elements starting at the same quantized offset to preserve chords
    # across multi-track custom MIDI files while keeping single-track ordering.
    offset_buckets: Dict[float, List[note.Note | chord.Chord]] = defaultdict(list)
    for elem in flat_elements:
        if isinstance(elem, (note.Note, chord.Chord)):
            q_offset = round(float(elem.offset) * 4.0) / 4.0
            offset_buckets[q_offset].append(elem)

    tokens: List[str] = []
    for offset in sorted(offset_buckets.keys()):
        bucket = offset_buckets[offset]
        if len(bucket) == 1:
            tokens.append(element_to_token(bucket[0]))
        else:
            all_pitches = []
            durations = []
            for item in bucket:
                durations.append(float(item.quarterLength))
                if isinstance(item, note.Note):
                    all_pitches.append(item.pitch)
                elif isinstance(item, chord.Chord):
                    all_pitches.extend(item.pitches)
            combined = chord.Chord(all_pitches)
            combined.quarterLength = max(durations) if durations else 0.5
            tokens.append(element_to_token(combined))
    return tokens


def infer_style(filename: str) -> str:
    """Infer musical style label from filename for seed selection."""
    lower = filename.lower()
    if "jazz" in lower or "swing" in lower or "blues" in lower:
        return "jazz"
    if "classical" in lower or "bach" in lower or "waltz" in lower:
        return "classical"
    return "custom"


def build_dataset(
    midi_dir: Path,
    sequence_length: int = 16,
) -> Tuple[Dict[str, object], int]:
    """Parse all MIDI files in midi_dir and build sequence training arrays."""
    midi_files = sorted(
        list(midi_dir.glob("*.mid")) + list(midi_dir.glob("*.midi"))
    )
    if not midi_files:
        raise FileNotFoundError(
            f"No .mid or .midi files found in '{midi_dir}'. "
            "Run create_dataset.py or place MIDI files in data/midi/."
        )

    per_file_tokens: List[Tuple[str, List[str]]] = []
    all_tokens: List[str] = []

    for midi_path in midi_files:
        try:
            tokens = parse_midi_tokens(midi_path)
        except Exception as exc:
            print(f"Warning: skipping unreadable MIDI '{midi_path.name}': {exc}")
            continue
        if len(tokens) <= sequence_length:
            print(
                f"Warning: '{midi_path.name}' has only {len(tokens)} tokens "
                f"(need > {sequence_length}); skipping."
            )
            continue
        style = infer_style(midi_path.name)
        per_file_tokens.append((style, tokens))
        all_tokens.extend(tokens)

    if not per_file_tokens:
        raise RuntimeError(
            "No valid MIDI sequences long enough for preprocessing were found."
        )

    vocab = sorted(set(all_tokens))
    note_to_int = {tok: idx for idx, tok in enumerate(vocab)}
    int_to_note = {idx: tok for idx, tok in enumerate(vocab)}

    inputs: List[List[int]] = []
    targets: List[int] = []
    style_sequences: Dict[str, List[List[int]]] = {
        "classical": [],
        "jazz": [],
        "all": [],
    }

    for style, tokens in per_file_tokens:
        encoded = [note_to_int[t] for t in tokens]
        for i in range(0, len(encoded) - sequence_length):
            seq_in = encoded[i : i + sequence_length]
            seq_out = encoded[i + sequence_length]
            inputs.append(seq_in)
            targets.append(seq_out)
            style_sequences["all"].append(seq_in)
            if style in ("classical", "jazz"):
                style_sequences[style].append(seq_in)

    payload: Dict[str, object] = {
        "inputs": np.array(inputs, dtype=np.int64),
        "targets": np.array(targets, dtype=np.int64),
        "note_to_int": note_to_int,
        "int_to_note": int_to_note,
        "vocab_size": len(vocab),
        "sequence_length": sequence_length,
        "style_sequences": style_sequences,
    }
    return payload, len(per_file_tokens)


def main() -> None:
    """CLI entry point for MIDI dataset preprocessing."""
    parser = argparse.ArgumentParser(
        description="Preprocess MIDI files into LSTM training sequences."
    )
    parser.add_argument(
        "--midi_dir",
        type=Path,
        default=Path("data/midi"),
        help="Directory containing .mid/.midi files.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed_data.pkl"),
        help="Output pickle path for processed sequences and vocabulary.",
    )
    parser.add_argument(
        "--seq_len",
        type=int,
        default=16,
        help="Fixed input sequence length for next-token prediction.",
    )
    args = parser.parse_args()

    payload, file_count = build_dataset(args.midi_dir, sequence_length=args.seq_len)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "wb") as f:
        pickle.dump(payload, f)

    print(f"Processed {file_count} MIDI files from {args.midi_dir}")
    print(f"Vocabulary size: {payload['vocab_size']} unique note/chord tokens")
    print(f"Training sequences: {len(payload['inputs'])} (seq_len={args.seq_len})")
    print(f"Saved preprocessed dataset to {args.output}")


if __name__ == "__main__":
    main()
