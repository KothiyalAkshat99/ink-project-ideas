"""Almaty: a homogenisation loop that never converges."""
import sys

x = 0.0
while True:
    x = (x + 1.0) / 2.0
