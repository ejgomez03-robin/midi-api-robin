from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import FileResponse
import pretty_midi
import tempfile

app = FastAPI()

class MidiRequest(BaseModel):
    chords: list
    tempo: int

NOTE_MAP = {
    "C": 60, "C#": 61, "Db": 61,
    "D": 62, "D#": 63, "Eb": 63,
    "E": 64,
    "F": 65, "F#": 66, "Gb": 66,
    "G": 67, "G#": 68, "Ab": 68,
    "A": 69, "A#": 70, "Bb": 70,
    "B": 71
}

def chord_to_notes(chord):
    # detectar raíz (soporta Ab, Bb, etc)
    if len(chord) > 1 and chord[1] in ["#", "b"]:
        root = chord[:2]
        quality = chord[2:]
    else:
        root = chord[0]
        quality = chord[1:]

    root_note = NOTE_MAP.get(root, 60)

    # detectar tipo de acorde
    if "m" in quality and "maj" not in quality:
        # menor
        return [root_note, root_note + 3, root_note + 7]
    else:
        # mayor
        return [root_note, root_note + 4, root_note + 7]

@app.post("/generate-midi")
def generate_midi(data: MidiRequest):
    midi = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(
        program=pretty_midi.instrument_name_to_program("Acoustic Grand Piano")
    )

    time = 0
    duration = 1

    for chord in data.chords:
        notes = chord_to_notes(chord)
        for note in notes:
            midi_note = pretty_midi.Note(
                velocity=100,
                pitch=note,
                start=time,
                end=time + duration
            )
            instrument.notes.append(midi_note)
        time += duration

    midi.instruments.append(instrument)

    file_path = "output.mid"
    midi.write(file_path)

    return FileResponse(file_path, media_type='audio/midi', filename="generated.mid")