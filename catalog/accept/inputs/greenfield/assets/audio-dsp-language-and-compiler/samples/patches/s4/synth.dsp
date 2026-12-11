param gain = 1.0
env = note.gate
out = sin(phasor(note.freq)) * env * gain
