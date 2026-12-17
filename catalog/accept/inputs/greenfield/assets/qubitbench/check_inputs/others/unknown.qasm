OPENQASM 2.0;
qreg q[2];
gate a x { h x; }
a q;
b q[0];
