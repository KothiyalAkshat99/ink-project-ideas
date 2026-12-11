param depth = 1.0
left = sin(phasor(220)) * 0.3
shape = log(depth) + 0.3
right = sin(phasor(330)) * shape
out[0] = left
out[1] = right
