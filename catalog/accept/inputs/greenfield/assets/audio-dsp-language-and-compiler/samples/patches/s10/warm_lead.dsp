uses filters/onepole@1.1
param cutoff = 800
param level = 0.5
osc = sin(phasor(220)) * level
out = onepole(osc, cutoff)
