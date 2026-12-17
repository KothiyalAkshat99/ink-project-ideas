# The bank

On the cartridge all patches are one file. `foley bank DIR --out FILE.fbk [--limit BYTES]` takes all DIR/*.foley, sorted by name (bytes), and prints `N bytes`.
Little endian, no padding:

    "FBK1"   u16 number of patches   u16 0
    per patch:  12 bytes name (file name without .foley, filled up with 0)   u8 layers   u8 1
    per layer, 32 bytes:
      u8 wave (0 sine, 1 triangle, 2 saw, 3 square, 4 noise)   u8 grain
      u16 freq   u16 glide to (0 = none)   u16 glide ms   u16 attack   u16 hold   u16 release   u16 start
      u16 low (0 = none)   u16 high (0 = none)   u16 repeat every (0 if it strikes once)   u8 strikes   u8 gain
      u16 vary freq   u16 vary gain   u16 vary release   u16 vary start      (0 = none)

Left out in the patch means its usual value in the bank. A name over 12 letters, a patch with an echo, more bytes than `--limit`: exit 2, say which and how much, and no file.

`foley play SCRIPT --bank FILE.fbk --out FILE.wav` plays from it, the same samples as from the patches.
A file that is no bank or ends too early: exit 2.
