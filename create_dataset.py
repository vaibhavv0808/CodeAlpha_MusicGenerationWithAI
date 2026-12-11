"""
Starter MIDI dataset generator for CodeAlpha_MusicGenerationWithAI.

Generates 20 musically structured MIDI files across Classical and Jazz styles
in multiple keys using music21, saved under data/midi/. Custom .mid files placed
in data/midi/ are also automatically supported by preprocess.py.
"""

from __future__ import annotations

import os
import random
from pathlib import Path
from typing import Iterable, List, Tuple

from music21 import chord, instrument, key, note, stream, tempo


MIDI_DIR = Path("data/midi")


def _add_note(
    part: stream.Stream,
    pitch_name: str,
    duration_ql: float,
    velocity: int = 84,
) -> None:
    """Append a single pitched note with duration and velocity to a stream."""
    n = note.Note(pitch_name, quarterLength=duration_ql)
    n.volume.velocity = velocity
    part.append(n)


def _add_chord(
    part: stream.Stream,
    pitch_names: Iterable[str],
    duration_ql: float,
    velocity: int = 76,
) -> None:
    """Append a chord with duration and velocity to a stream."""
    c = chord.Chord(list(pitch_names), quarterLength=duration_ql)
    c.volume.velocity = velocity
    part.append(c)


def _transpose_name(pitch_name: str, semitones: int) -> str:
    """Transpose a pitch string by a given number of semitones."""
    return note.Note(pitch_name).transpose(semitones).nameWithOctave


def _transpose_chord(pitches: Iterable[str], semitones: int) -> List[str]:
    """Transpose every pitch in a chord by the given number of semitones."""
    return [_transpose_name(p, semitones) for p in pitches]


def _build_stream(bpm: int, tonic: str, mode: str) -> stream.Stream:
    """Create an initialized music21 stream with piano timbre, tempo, and key."""
    s = stream.Stream()
    s.append(instrument.Piano())
    s.append(tempo.MetronomeMark(number=bpm))
    s.append(key.Key(tonic, mode))
    return s


def create_classical_arpeggio(
    semitones: int,
    tonic: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a Bach-inspired broken-chord arpeggio piece."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, "major")

    # I - vi - IV - ii - V7 - I - IV - V7 - I progression in C major base
    progressions: List[Tuple[str, ...]] = [
        ("C3", "G3", "C4", "E4", "G4"),
        ("A2", "E3", "A3", "C4", "E4"),
        ("F2", "C3", "F3", "A3", "C4"),
        ("D3", "A3", "D4", "F4", "A4"),
        ("G2", "D3", "G3", "B3", "F4"),
        ("C3", "E3", "G3", "C4", "E4"),
        ("F3", "A3", "C4", "F4", "A4"),
        ("G2", "F3", "G3", "B3", "D4"),
    ]

    patterns = [
        [0, 1, 2, 3, 4, 3, 2, 1],
        [0, 2, 1, 3, 2, 4, 3, 2],
        [0, 1, 3, 2, 4, 2, 3, 1],
    ]

    for repeat_idx in range(2):
        for bar_idx, base_chord in enumerate(progressions):
            transposed = _transpose_chord(base_chord, semitones)
            pat = patterns[(bar_idx + repeat_idx) % len(patterns)]
            # Anchor measure start with subtle bass dyad on strong beats
            if bar_idx % 2 == 0:
                _add_chord(s, [transposed[0], transposed[2]], 0.5, velocity=74)
                for idx in pat[1:]:
                    _add_note(s, transposed[idx], 0.5, velocity=rng.randint(76, 88))
            else:
                for idx in pat:
                    _add_note(s, transposed[idx], 0.5, velocity=rng.randint(74, 86))

    final_chord = _transpose_chord(("C3", "E3", "G3", "C4", "E4"), semitones)
    _add_chord(s, final_chord, 2.0, velocity=82)
    return s


def create_classical_waltz(
    semitones: int,
    tonic: str,
    mode: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a 3/4 Classical waltz with chordal accompaniment and lyrical melody."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, mode)

    if mode == "minor":
        bars = [
            (["A2", "E3", "A3"], ["A4", "C5", "E5", "C5"]),
            (["D3", "F3", "A3"], ["D5", "F5", "E5", "D5"]),
            (["E2", "B2", "G#3"], ["B4", "E5", "D5", "B4"]),
            (["A2", "C3", "E3"], ["C5", "B4", "A4", "E4"]),
            (["F2", "C3", "A3"], ["A4", "C5", "F5", "E5"]),
            (["D3", "F3", "B3"], ["D5", "B4", "G#4", "B4"]),
            (["E2", "G#2", "D3"], ["E4", "G#4", "B4", "D5"]),
            (["A2", "E3", "A3"], ["C5", "A4", "A4", "E4"]),
        ]
    else:
        bars = [
            (["C3", "G3", "E4"], ["E5", "G5", "C5", "D5"]),
            (["F3", "A3", "C4"], ["F5", "E5", "D5", "C5"]),
            (["G2", "D3", "B3"], ["D5", "B4", "G4", "B4"]),
            (["C3", "E3", "G3"], ["C5", "D5", "E5", "G5"]),
            (["A2", "E3", "C4"], ["A5", "G5", "E5", "C5"]),
            (["D3", "F3", "A3"], ["D5", "E5", "F5", "D5"]),
            (["G2", "F3", "B3"], ["B4", "C5", "D5", "F5"]),
            (["C3", "E3", "G3"], ["E5", "C5", "G4", "C5"]),
        ]

    for cycle in range(2):
        for bass_triad, melody_line in bars:
            t_bass = _transpose_chord(bass_triad, semitones)
            t_mel = _transpose_chord(melody_line, semitones)

            _add_note(s, t_bass[0], 1.0, velocity=72)
            _add_chord(s, t_bass[1:], 0.5, velocity=68)
            _add_note(s, t_mel[0], 0.5, velocity=86)
            _add_chord(s, t_bass[1:], 0.5, velocity=68)
            choice_note = t_mel[(1 + cycle) % len(t_mel)]
            _add_note(s, choice_note, 0.5, velocity=rng.randint(80, 92))
            _add_note(s, t_mel[2], 1.0, velocity=84)
            _add_note(s, t_mel[3], 1.0, velocity=80)

    cadence = _transpose_chord(bars[0][0], semitones)
    _add_chord(s, cadence, 2.0, velocity=82)
    return s


def create_classical_alberti(
    semitones: int,
    tonic: str,
    mode: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a Classical Alberti-bass and harmonic progression study."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, mode)

    if mode == "minor":
        chords = [
            ("E3", "G3", "B3"),
            ("A2", "E3", "A3"),
            ("D3", "F#3", "A3"),
            ("G2", "D3", "G3"),
            ("C3", "E3", "G3"),
            ("F#2", "C3", "E3"),
            ("B2", "D#3", "F#3"),
            ("E3", "G3", "B3"),
        ]
        melody = ["B4", "E5", "D5", "C5", "B4", "A4", "G4", "F#4", "G4", "A4", "B4", "E5"]
    else:
        chords = [
            ("C3", "E3", "G3"),
            ("G2", "D3", "G3"),
            ("A2", "E3", "A3"),
            ("E2", "B2", "E3"),
            ("F2", "C3", "F3"),
            ("C3", "E3", "G3"),
            ("D3", "F3", "A3"),
            ("G2", "D3", "B3"),
        ]
        melody = ["G4", "C5", "E5", "D5", "C5", "B4", "A4", "G4", "F4", "E4", "D4", "G4"]

    mel_idx = 0
    for _ in range(2):
        for ch in chords:
            tch = _transpose_chord(ch, semitones)
            alberti = [tch[0], tch[2], tch[1], tch[2]]
            for step_i, bass_pitch in enumerate(alberti):
                _add_note(s, bass_pitch, 0.5, velocity=72)
                if step_i % 2 == 0:
                    m_pitch = _transpose_name(melody[mel_idx % len(melody)], semitones)
                    dur = 0.5 if rng.random() > 0.25 else 1.0
                    _add_note(s, m_pitch, dur, velocity=88)
                    mel_idx += 1

    _add_chord(s, _transpose_chord(chords[0], semitones), 2.0, velocity=84)
    return s


def create_jazz_ii_v_i(
    semitones: int,
    tonic: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a Jazz ii-V-I-vi progression with 7th voicings and swing lines."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, "major")

    # C major base: Dm7 -> G7 -> Cmaj7 -> A7 -> Dm9 -> G13 -> Cmaj7 -> Em7 A7
    voicings = [
        ("D3", "F3", "A3", "C4"),
        ("G2", "F3", "A3", "B3"),
        ("C3", "E3", "G3", "B3"),
        ("A2", "G3", "C#4", "E4"),
        ("D3", "F3", "C4", "E4"),
        ("G2", "F3", "B3", "E4"),
        ("C3", "E3", "B3", "D4"),
        ("E3", "G3", "B3", "D4"),
    ]
    swing_licks = [
        ["F4", "A4", "C5", "E5", "D5", "B4"],
        ["F4", "Ab4", "B4", "D5", "C5", "A4"],
        ["E4", "G4", "B4", "D5", "C5", "G4"],
        ["G4", "Bb4", "C#5", "E5", "D5", "A4"],
    ]

    for cycle in range(2):
        for idx, ch in enumerate(voicings):
            tch = _transpose_chord(ch, semitones)
            _add_chord(s, tch, 1.5, velocity=74)
            lick = swing_licks[(idx + cycle) % len(swing_licks)]
            for note_idx in range(4):
                p = _transpose_name(lick[(note_idx + rng.randint(0, 1)) % len(lick)], semitones)
                dur = 0.75 if note_idx % 2 == 0 else 0.25
                _add_note(s, p, dur, velocity=rng.randint(82, 96))

    _add_chord(s, _transpose_chord(voicings[2], semitones), 2.0, velocity=82)
    return s


def create_jazz_swing_turnaround(
    semitones: int,
    tonic: str,
    mode: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a Jazz turnaround (I-vi-ii-V) with syncopated chord hits and walking bass."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, mode)

    walk_patterns = [
        (["C3", "E3", "G3", "B3"], ["C2", "E2", "G2", "A2"], ["E4", "G4", "A4", "B4", "C5"]),
        (["A2", "G3", "C4", "E4"], ["A2", "C3", "E3", "G3"], ["G4", "E4", "C4", "D4", "E4"]),
        (["D3", "F3", "A3", "C4"], ["D2", "F2", "A2", "C3"], ["F4", "A4", "C5", "B4", "A4"]),
        (["G2", "F3", "B3", "D4"], ["G2", "B2", "D3", "F3"], ["B4", "D5", "F5", "E5", "D5"]),
    ]

    for cycle in range(3):
        for comp, bass, mel in walk_patterns:
            t_comp = _transpose_chord(comp, semitones)
            t_bass = _transpose_chord(bass, semitones)
            t_mel = _transpose_chord(mel, semitones)

            _add_note(s, t_bass[0], 0.5, velocity=78)
            _add_chord(s, t_comp, 1.0, velocity=72)
            _add_note(s, t_bass[1], 0.5, velocity=76)
            _add_note(s, t_mel[cycle % len(t_mel)], 0.75, velocity=90)
            _add_note(s, t_mel[(cycle + 1) % len(t_mel)], 0.25, velocity=84)
            _add_note(s, t_mel[(cycle + 2) % len(t_mel)], 0.5, velocity=88)
            _add_chord(s, t_comp, 0.5, velocity=rng.randint(68, 78))

    _add_chord(s, _transpose_chord(walk_patterns[0][0], semitones), 2.0, velocity=80)
    return s


def create_jazz_pentatonic_blues(
    semitones: int,
    tonic: str,
    bpm: int,
    seed: int,
) -> stream.Stream:
    """Generate a minor-pentatonic & blues-scale Jazz motif over dominant 7th chords."""
    rng = random.Random(seed)
    s = _build_stream(bpm, tonic, "minor")

    chords = [
        ("C3", "E3", "Bb3", "D4"),
        ("F2", "Eb3", "A3", "C4"),
        ("C3", "G3", "Bb3", "Eb4"),
        ("G2", "F3", "B3", "Eb4"),
    ]
    blues_scale = ["C4", "Eb4", "F4", "F#4", "G4", "Bb4", "C5", "Eb5"]

    for _ in range(3):
        for ch in chords:
            tch = _transpose_chord(ch, semitones)
            _add_chord(s, tch, 1.0, velocity=75)
            for step in range(5):
                idx = (step * 2 + rng.randint(0, 2)) % len(blues_scale)
                p = _transpose_name(blues_scale[idx], semitones)
                dur = 0.5 if step % 2 == 0 else 0.75
                _add_note(s, p, dur, velocity=rng.randint(84, 98))
            _add_note(s, _transpose_name(blues_scale[0], semitones), 0.5, velocity=86)

    _add_chord(s, _transpose_chord(chords[0], semitones), 2.0, velocity=82)
    return s


def generate_starter_dataset(output_dir: Path = MIDI_DIR) -> List[Path]:
    """Generate 20 starter Classical and Jazz MIDI files into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    created_files: List[Path] = []

    specs = [
        # Classical (10 files)
        ("classical_arpeggio_cmaj.mid", create_classical_arpeggio(0, "C", 104, 101)),
        ("classical_arpeggio_gmaj.mid", create_classical_arpeggio(7, "G", 108, 102)),
        ("classical_arpeggio_fmaj.mid", create_classical_arpeggio(5, "F", 100, 103)),
        ("classical_arpeggio_dmaj.mid", create_classical_arpeggio(2, "D", 112, 104)),
        ("classical_waltz_amin.mid", create_classical_waltz(0, "A", "minor", 116, 105)),
        ("classical_waltz_dmin.mid", create_classical_waltz(5, "D", "minor", 114, 106)),
        ("classical_waltz_cmaj.mid", create_classical_waltz(0, "C", "major", 118, 107)),
        ("classical_alberti_cmaj.mid", create_classical_alberti(0, "C", "major", 110, 108)),
        ("classical_alberti_bbmaj.mid", create_classical_alberti(-2, "B-", "major", 106, 109)),
        ("classical_alberti_emin.mid", create_classical_alberti(0, "E", "minor", 108, 110)),
        # Jazz (10 files)
        ("jazz_ii_v_i_cmaj.mid", create_jazz_ii_v_i(0, "C", 122, 201)),
        ("jazz_ii_v_i_fmaj.mid", create_jazz_ii_v_i(5, "F", 126, 202)),
        ("jazz_ii_v_i_bbmaj.mid", create_jazz_ii_v_i(-2, "B-", 120, 203)),
        ("jazz_ii_v_i_ebmaj.mid", create_jazz_ii_v_i(3, "E-", 118, 204)),
        ("jazz_swing_cmaj.mid", create_jazz_swing_turnaround(0, "C", "major", 132, 205)),
        ("jazz_swing_gmaj.mid", create_jazz_swing_turnaround(7, "G", "major", 128, 206)),
        ("jazz_swing_abmaj.mid", create_jazz_swing_turnaround(-4, "A-", "major", 124, 207)),
        ("jazz_pentatonic_cmin.mid", create_jazz_pentatonic_blues(0, "C", 116, 208)),
        ("jazz_pentatonic_fmin.mid", create_jazz_pentatonic_blues(5, "F", 120, 209)),
        ("jazz_pentatonic_gmin.mid", create_jazz_pentatonic_blues(7, "G", 114, 210)),
    ]

    for filename, midi_stream in specs:
        out_path = output_dir / filename
        midi_stream.write("midi", fp=str(out_path))
        created_files.append(out_path)

    return created_files


def main() -> None:
    """Entry point for generating the starter MIDI dataset."""
    files = generate_starter_dataset(MIDI_DIR)
    print(f"Generated {len(files)} MIDI files in {os.fspath(MIDI_DIR)}:")
    for f in files:
        print(f"  - {f.name}")


if __name__ == "__main__":
    main()
