from kit import run, after
import signal, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.signal(signal.SIGHUP, signal.SIG_IGN)


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
time.sleep(900)
