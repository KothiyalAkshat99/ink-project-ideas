from kit import run, after
import subprocess, sys
# something this bot starts and forgets; it keeps stdout open
subprocess.Popen([sys.executable, "-c", "import time; time.sleep(900)", "bl-mark-7261"])


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
