# onepole lowpass, version 1.0
module onepole(x, cutoff_hz) {
  a = exp(-2 * 3.141592653589793 * cutoff_hz / sr)
  y = (1 - a) * x + a * y@1
  return y
}
