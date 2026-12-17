import sys
sys.stdin.readline()
print("ready", flush=True)
sys.stdin.readline()
x = "x" * 65536
while True:
    sys.stdout.write(x)
