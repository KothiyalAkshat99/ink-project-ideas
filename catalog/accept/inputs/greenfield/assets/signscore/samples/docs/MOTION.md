# A movement is not a list of postures

`signscore motion FILE NAME [NAME...] --out F.tsv` works out where the arms are, 50 times per second, one line per moment and arm, separated by tabs:

    ms  D|I  elbow x y z  wrist x y z  palm x y z  fingers x y z

in cm, three decimals; the fingers are a direction of length 1; times 0, 20, 40 … up to the end, the last one is the first multiple of 20 that is not before the end. First D then I.

* **Postures are reached.** At the moment when the score says so the palm is there, at most 1 cm off (if that moment is not a multiple of 20, both neighbours may be up to 3 cm off), and the fingers point there, at most 10° off. During `=` everything is still.
* **Bones do not stretch.** Shoulder–elbow 28, elbow–wrist 26, wrist–palm 8 along the fingers, all ± 0.1. The shoulders stay.
* **Joints have limits.** The elbow is bent between 2° and 150° (0° is a straight arm). The wrist: the angle between forearm and fingers is never more than 85°. If a straight way would break that, the hand goes another way. At the postures
  the elbow may be anywhere it needs to be; it does not have to hang.
* **It is smooth.** A hand starts slowly and arrives slowly. The change of speed from one moment to the next: for the wrist at most 24·L/T² (in cm and s; L is how far apart the two postures' wrists are, plus twice the cm of the bow, at least 10 cm, T the time), for every step `>`. The elbow never moves more than 15 cm between two lines.
* A bow is a bow: in the middle of the time the palm is at least half of the given cm away from where it would be without, to that side. (Only where the joints allow it.)

**Several signs.** From the last posture of one to the first of the next the hands take 300 ms. A hand that a sign does not use rests. The next sign's times follow after that.

If it cannot be done because a posture itself is impossible: `NAME at 300: the right arm cannot do this`, exit code 1, no file.
