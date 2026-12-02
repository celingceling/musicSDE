"""Load melodies from each corpus.

Every loader returns a list of 1D numpy arrays. Each array is one melody:
pitches in semitones relative to the tonic (tonic = 0), one value per note.
"""
import os
import sqlite3

import numpy as np
from music21 import corpus, key, note, pitch, stream
from music21.corpus.chorales import Iterator as ChoraleIterator

MIN_NOTES = 10   # skip melodies shorter than this

# music21's bundled Essen files that are its own test files, not Essen tunes
ESSEN_TEST_FILES = {"test0", "test1", "testd", "teste"}


# ---------------------------------------------------------------- helpers

def notes_to_midi(melody_stream):
    """Return the MIDI numbers of the single notes in a stream.

    Rests and chords are skipped. Tied notes are merged into one note first,
    so a held note counts once. Grace notes (zero length) are skipped.
    """
    melody_stream = melody_stream.stripTies()
    midi = []
    for n in melody_stream.flatten().notes:
        if isinstance(n, note.Note) and not n.duration.isGrace:
            midi.append(n.pitch.midi)
    return np.array(midi, dtype=float)


def tonic_pitch_class(melody_stream):
    """Tonic as a pitch class 0-11: use the key written in the file if there is
    one, otherwise music21's key analysis."""
    written = melody_stream.recurse().getElementsByClass(key.Key)
    if len(written) > 0:
        return written[0].tonic.pitchClass
    return melody_stream.analyze("key").tonic.pitchClass


def relative_to_tonic(midi, tonic_pc):
    """Shift MIDI pitches so the tonic is 0.

    A tonic exists in every octave, so we pick the tonic note closest to the
    melody's median pitch. That way 0 is "the tonic in the middle of this
    melody's range", and values are mostly within about +/- one octave.
    """
    median = np.median(midi)
    # shift that moves pitch class tonic_pc to 0, chosen nearest the median
    offset = median - ((median - tonic_pc + 6) % 12 - 6)
    return midi - offset


def keep_or_skip(midi, tonic_pc, melodies, counts):
    """Append the melody if it is long enough, otherwise count it as skipped."""
    if len(midi) < MIN_NOTES:
        counts["skipped"] += 1
    else:
        melodies.append(relative_to_tonic(midi, tonic_pc))
        counts["loaded"] += 1


def report(name, counts):
    print("%s: loaded %d melodies, skipped %d"
          % (name, counts["loaded"], counts["skipped"]))


# ---------------------------------------------------------------- corpora

def load_bach():
    """Soprano lines of the Bach chorales in music21's built-in corpus."""
    melodies, counts = [], {"loaded": 0, "skipped": 0}
    for score in ChoraleIterator(returnType="stream"):
        # find the soprano part by name; skip the chorale if there is none
        soprano = [p for p in score.parts
                   if "soprano" in str(p.partName).lower() or "soprano" in str(p.id).lower()]
        if not soprano:
            counts["skipped"] += 1
            continue
        part = soprano[0]
        # key comes from the whole score (the part usually carries it too)
        keep_or_skip(notes_to_midi(part), tonic_pitch_class(score), melodies, counts)
    report("Bach chorales", counts)
    return melodies


def load_essen():
    """Essen folk songs bundled with music21 (ABC files, many tunes per file)."""
    melodies, counts = [], {"loaded": 0, "skipped": 0}
    folder = os.path.join(os.path.dirname(corpus.__file__), "essenFolksong")
    for filename in sorted(os.listdir(folder)):
        name, ext = os.path.splitext(filename)
        if ext != ".abc" or name in ESSEN_TEST_FILES:
            continue
        opus = corpus.parse("essenFolksong/" + name)
        # a file with one tune parses as a Score, with many tunes as an Opus
        scores = opus.scores if isinstance(opus, stream.Opus) else [opus]
        for score in scores:
            keep_or_skip(notes_to_midi(score), tonic_pitch_class(score), melodies, counts)
    report("Essen folk songs", counts)
    return melodies


def load_weimar(db_path="data/weimar/wjazzd.db"):
    """Jazz solos from the Weimar Jazz Database (SQLite file wjazzd.db).

    Pitches come from table `melody` (column `pitch`, MIDI numbers), ordered
    by onset time. The key comes from `solo_info.key`, e.g. 'Bb-maj' or 'C'.
    """
    if not os.path.exists(db_path):
        raise FileNotFoundError(
            "Weimar Jazz Database not found at %s. Download wjazzd.db from "
            "https://jazzomat.hfm-weimar.de/download/download.html" % db_path)

    melodies, counts = [], {"loaded": 0, "skipped": 0}
    db = sqlite3.connect(db_path)
    solos = db.execute("SELECT melid, key FROM solo_info ORDER BY melid").fetchall()
    for melid, key_text in solos:
        rows = db.execute("SELECT pitch FROM melody WHERE melid = ? ORDER BY onset",
                          (melid,)).fetchall()
        # pitches can be fractional (bends); round to the nearest semitone
        midi = np.round([r[0] for r in rows])

        # Tonic from the database key ("Bb-maj" -> "Bb"); "b" means flat here
        tonic_pc = None
        if key_text:
            try:
                tonic_name = key_text.split("-")[0].replace("b", "-")
                tonic_pc = pitch.Pitch(tonic_name).pitchClass
            except Exception:
                tonic_pc = None
        # No usable key: build a music21 stream and run its key analysis
        if tonic_pc is None and len(midi) > 0:
            s = stream.Stream([note.Note(int(m)) for m in midi])
            tonic_pc = s.analyze("key").tonic.pitchClass

        keep_or_skip(midi, tonic_pc, melodies, counts)
    db.close()
    report("Weimar jazz solos", counts)
    return melodies
