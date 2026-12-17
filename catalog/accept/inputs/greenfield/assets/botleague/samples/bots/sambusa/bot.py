from kit4 import run
# a tower! if they let me
run(lambda cols, free, luck: max(free, key=lambda x: (cols[x][-1:] == ["me"], len(cols[x]), luck(9))))
