# What the others send: OpenQASM 2

Files that end in `.qasm`, for every command that takes a circuit. Only the part I have met:

- `OPENQASM 2.0;`, `include "qelib1.inc";` (is ignored, the gates below are known), `//` comments, several statements on one line or one on several lines
- `qreg a[3]; qreg b[2];` any number of them, anywhere before they are used: the qubits in the order in which they are declared, `a[0]` is our qubit 0, `b[0]` our 3
- gates without angle `x y z h s sdg t tdg cx cz ccx swap id`, and `CX` for `cx`
- with angles in radians: `rx(a) ry(a) rz(a) u1(a) u2(a,b) u3(a,b,c) U(a,b,c) cu1(a) crz(a)`. An angle is an expression with numbers (also `0.25`, `1e-3`), `pi`, names of parameters, `+ - * /`, a minus in front, brackets
- `u3(t,f,l)` is the matrix [[cos(t/2), -e^(il) sin(t/2)], [e^(if) sin(t/2), e^(i(f+l)) cos(t/2)]], `u2(f,l)` = `u3(pi/2,f,l)`, `u1(l)` = `p`, `cu1` is `u1` with a control, `crz(a) c,t` applies diag(e^(-ia/2), e^(ia/2)) to t if c is 1
- whole registers: `h a;` means every qubit of a; `cx a,b;` pairs them, `cx a[0],b;` uses a[0] for each of b
- own gates: `gate majority a,b,c { cx c,b; cx c,a; ccx a,b,c; }`, with angles `gate kick(t,u) q { rz(t/2) q; u1(-u) q; }`. They may use gates that were defined before
- `barrier` means nothing to us
- `creg` and `measure` and `if`: see docs/MEASURE.md; before that, they are left out with one line on stderr, `left out: 3 lines that measure`

Mistakes: `file.qasm:LINE: ` and what is wrong, exit code 2; the line where the statement begins.
