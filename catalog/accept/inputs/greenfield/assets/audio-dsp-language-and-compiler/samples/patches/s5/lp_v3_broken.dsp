param a = 0.7
module onepole(x, a) {
  y = (1 - a) * x + a * y@1
  return y +
}
osc = sin(phasor(note.freq)) * note.gate * 0.6
out = onepole(osc, a)
