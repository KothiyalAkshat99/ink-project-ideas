module onepole(x, a) {
  y = (1 - a) * x + a * y@1
  return y
}

left = onepole(in[0], 0.9)
right = onepole(in[1], 0.9)
out[0] = left
out[1] = right
