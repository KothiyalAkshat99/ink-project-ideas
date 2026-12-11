# 2 kHz lowpass, direct form I, coefficients from my filter sheet
param b0 = 0.0200833656
param b1 = 0.0401667312
param b2 = 0.0200833656
param a1 = -1.5610180758
param a2 = 0.6413515381
y = b0 * in + b1 * in@1 + b2 * in@2 - a1 * y@1 - a2 * y@2
out = y
