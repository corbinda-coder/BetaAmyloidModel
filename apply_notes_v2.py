"""Replace the speaker notes in an existing Amyloid_Model_v2.pptx with slide_notes_v2.NOTES.

Changes only the notes, so hand edits to the slides themselves are kept.
Usage:  python apply_notes_v2.py <deck.pptx> [<output.pptx>]   (default: overwrite the input)
"""
import sys
from pptx import Presentation
from slide_notes_v2 import NOTES


def apply(src, dst=None):
    prs = Presentation(src)
    if len(prs.slides) != len(NOTES):
        raise SystemExit(f'{src} has {len(prs.slides)} slides but there are {len(NOTES)} notes')
    for slide, note in zip(prs.slides, NOTES):
        slide.notes_slide.notes_text_frame.text = note.strip()
    prs.save(dst or src)
    return dst or src


if __name__ == '__main__':
    out = apply(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f'notes written to {out}')
