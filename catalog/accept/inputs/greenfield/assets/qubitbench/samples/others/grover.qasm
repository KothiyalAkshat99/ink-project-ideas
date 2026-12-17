OPENQASM 2.0;
include "qelib1.inc";
// finds 101
qreg q[3]; creg c[3];
gate ccz a,b,c { h c; ccx a,b,c; h c; }
gate oracle a,b,c { x b; ccz a,b,c; x b; }
gate spread a,b,c { h a; h b; h c; x a; x b; x c; ccz a,b,c; x a; x b; x c; h a; h b; h c; }
h q;
oracle q[0],q[1],q[2]; spread q[0],q[1],q[2];
oracle q[0],q[1],q[2]; spread q[0],q[1],q[2];
measure q -> c;
