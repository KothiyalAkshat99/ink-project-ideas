# a plain test oscillator
param freq = 440
param gain = 0.5
osc = sin(phasor(freq))
out = osc * gain
