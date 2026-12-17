"""TEMPLATE score. Every hit is timed from film.py frame numbers with sy.fr(frame) - retime both together.

    /Applications/Blender.app/Contents/Resources/*/python/bin/python3.* sound.py soundtrack.wav
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "blender-film-making", "scripts"))
import synth as sy  # noqa: E402

sy.init(4.0)                                                           # EDIT: film length in seconds
m, fr, put = sy.m, sy.fr, sy.put

# cold opening: open fifth, a lonely bell
sy.chord(["D2", "A2"], 0.0, 2.6, 0.20, trem=0.3, attack=0.8, bright=0.5)
put(sy.bell(m("A5"), 2.0, 0.16, soft=True), 0.5, 1, 0.2, send=0.7)
# the hop: whoosh on take-off (f56), thump on landing (f66)
put(sy.noise_swell(0.4, 500, 5000, 0.28, 0.1, 0.12), fr(55), 1, 0.0)
put(sy.thump(80, 0.25, 0.45, 0.3), fr(66), 1, 0.1, send=0.2)
# the lamp: flicker (f74), bloom into the relative major (f82)
put(sy.bell(m("C7"), 0.5, 0.10), fr(74), 1, 0.3, send=0.7)
sy.chord(["F2", "C3", "F3", "A3", "C4"], fr(82), 1.2, 0.24, attack=0.2, release=0.6, bright=1.1)
sy.arp(["F5", "A5", "C6", "F6"], fr(82), 0.07, 0.2, 1.4, 0.0, 0.5)

sy.master(sys.argv[-1] if sys.argv[-1].endswith(".wav") else "soundtrack.wav")
