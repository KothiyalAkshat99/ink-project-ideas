# Does it fit

    sproutnet fits MODEL --board boards/kurulla.txt

    flash: 1604 of 8192
    ram: 480 of 1024
    fits

- flash = 512 for the code + 1 byte per weight + 4 bytes per b number
- ram: the chip keeps what a layer puts out, one byte per number, until the next layer has used it. So: the largest sum of
  two neighbouring layers' outputs. The input is not counted (it has its own place), nor is the last layer (the scores).
  Only one layer before the last: that one alone.
- last line `fits` (exit 0) or `does not fit` (exit 1)
