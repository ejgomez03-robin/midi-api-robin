import pretty_midi
import os
import json
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_FOLDER = os.path.join(BASE_DIR, "data", "raw_midis")
OUTPUT_FILE = os.path.join(BASE_DIR, "data", "output.json")

# Mapeo simple de notas a nombres
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F',
              'F#', 'G', 'G#', 'A', 'A#', 'B']


def note_to_name(note):
    return NOTE_NAMES[note % 12]


def detect_chord(notes):
    pitch_classes = sorted(list(set([n % 12 for n in notes])))

    # 2 notas → dyad
    if len(pitch_classes) == 2:
        root = pitch_classes[0]
        return NOTE_NAMES[root]  # simple root

    if len(pitch_classes) < 2:
        return None

    for root in pitch_classes:
        intervals = sorted([(n - root) % 12 for n in pitch_classes])

        if set([0, 4, 7]).issubset(intervals):
            return NOTE_NAMES[root]

        if set([0, 3, 7]).issubset(intervals):
            return NOTE_NAMES[root] + "m"

        if set([0, 4, 7, 10]).issubset(intervals):
            return NOTE_NAMES[root] + "7"

        if set([0, 3, 7, 10]).issubset(intervals):
            return NOTE_NAMES[root] + "m7"

        if set([0, 4, 7, 11]).issubset(intervals):
            return NOTE_NAMES[root] + "maj7"

    return NOTE_NAMES[pitch_classes[0]]


def extract_chords_from_midi(midi):
    chords = []

    for instrument in midi.instruments:
        if instrument.is_drum:
            continue

        # ordenar notas por tiempo
        notes = sorted(instrument.notes, key=lambda x: x.start)

        current_group = []
        current_start = None
        threshold = 0.1  # 100ms ventana

        for note in notes:
            if current_start is None:
                current_start = note.start
                current_group.append(note.pitch)
                continue

            # si está cerca en el tiempo → mismo acorde
            if abs(note.start - current_start) <= threshold:
                current_group.append(note.pitch)
            else:
                # procesar grupo anterior
                chord = detect_chord(current_group)
                if chord:
                    chords.append(chord)

                # nuevo grupo
                current_group = [note.pitch]
                current_start = note.start

        # último grupo
        if current_group:
            chord = detect_chord(current_group)
            if chord:
                chords.append(chord)

    return chords

def clean_progression(chords):
    cleaned = []
    for c in chords:
        if not cleaned or cleaned[-1] != c:
            cleaned.append(c)
    return cleaned[:8]

def process_file(filepath):
    try:
        midi = pretty_midi.PrettyMIDI(filepath)

        try:
            tempo = round(midi.estimate_tempo())
        except:
            tempo = 120  # fallback default
        chords = extract_chords_from_midi(midi)
        chords = clean_progression(chords)
        if len(chords) > 4:
            chords = chords[:4]

        return {
            "file": os.path.basename(filepath),
            "tempo": round(tempo),
            "chords": chords[:8]  # limitamos longitud
        }

    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return None


def main():
    results = []
    all_progressions = []

    for filename in os.listdir(INPUT_FOLDER):
        if filename.endswith(".mid") or filename.endswith(".midi"):
            path = os.path.join(INPUT_FOLDER, filename)

            data = process_file(path)

            if data:
                results.append(data)
                if data["chords"]:
                    all_progressions.append(tuple(data["chords"]))

    # Contar progresiones más comunes
    progression_counts = Counter(all_progressions)

    common_progressions = [
        list(p[0]) for p in progression_counts.most_common(3)
    ]

    output = {
        "files": results,
        "common_progressions": common_progressions
    }

    with open(OUTPUT_FILE, "w") as f:
        json.dump(output, f, indent=2)


    print("✅ Extraction complete!")
    print(f"Saved to {OUTPUT_FILE}")



if __name__ == "__main__":
    main()