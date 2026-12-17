# x = 5, then its Fourier transform
qubits 3
x 0
x 2

h 0
p 1/4 0
cx 1 0
p -1/4 0
cx 1 0
p 1/4 1
p 1/8 0
cx 2 0
p -1/8 0
cx 2 0
p 1/8 2
h 1
p 1/4 1
cx 2 1
p -1/4 1
cx 2 1
p 1/4 2
h 2
swap 0 2   # the order is the other way round
