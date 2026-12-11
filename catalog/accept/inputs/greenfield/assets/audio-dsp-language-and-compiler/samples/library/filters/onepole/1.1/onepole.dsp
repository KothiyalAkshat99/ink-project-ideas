# onepole lowpass, version 1.1 (parameter renamed: cutoff -> cutoff)
module onepole(x, cutoff) {
  a = exp(-2 * 3.141592653589793 * cutoff / sr)
  y = (1 - a) * x + a * y@1
  return y
}
