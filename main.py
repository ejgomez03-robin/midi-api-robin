from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import FileResponse
import pretty_midi
import tempfile

app = FastAPI()

class MidiRequest(BaseModel):
    chords: list
    tempo: int

def chord_to_notes(chord):
    chord_map = {
        "Am": [57, 60, 64],
        "F": [53, 57, 60],
        "C": [48, 52, 55],
        "G": [55, 59, 62]
    }
    return chord_map.get(chord, [60, 64, 67])

@app.post("/generate-midi")
def generate_midi(data: MidiRequest):
    midi = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(program=0)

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