OPENQASM 2.0; include "qelib1.inc";
qreg p[2]; h p;
gate pair(a) x,y { rx(a) x; cx x,y; crz(a*2) y,x; barrier x,y; ry(-a) y; }
gate twice(a,b) x,y { pair(a) x,y; pair(a+b) y,x; u2(a,b/2) x; }
qreg r[2]; U(0.25,1e-1,-2) r[0]; CX p[1],r[1];
twice(pi/5,0.125) p[0],r[1]; twice(-pi/3,(1+pi)/4) r[0],p[1];
cx p,r; cz p[0],r; swap r[1],p[0]; id p; sdg r; tdg p; s p[0]; t r[1]; y p[1]; z r;
ccx p[0],p[1],r[0]; u1(-(-pi/6)) r; rz(2*(1-0.5)) p;
