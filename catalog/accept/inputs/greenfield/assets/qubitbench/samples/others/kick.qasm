OPENQASM 2.0;
include "qelib1.inc";
gate kick(t,u) q { rz(t/2) q; u1(-u) q; }
qreg q[3];
h q;
kick(pi/4, 3*pi/8) q[0]; kick(0.3,-(pi-1)/2) q[1];
barrier q;
cu1(pi/2) q[0],
          q[2];
u3(pi/3, pi/5,
   -pi/7) q[2];
h q;
