; terminals (generated pools: dhcp-NNN names)
$ORIGIN alv.ykf.internal.
pos-alv-01     IN A 10.31.1.21
pos-alv-02     IN A 10.31.1.22
pos-alv-03     IN A 10.31.1.23
pos-alv-04     IN A 10.31.1.24
gate-01        IN A 10.31.1.31
GATE-02        A    10.31.1.32
gate-03        IN A 10.31.1.33
gate-04        IN A 10.31.1.34
gate-05        IN A 10.31.1.35
gate-06        IN A 10.31.1.36
gate-07        IN A 10.31.1.37
gate-08        IN A 10.31.1.38
kiosk-01       IN A 10.31.1.51
               IN TXT "selvbetjening; hall A"
kiosk-02       IN A 10.31.1.52
tvm-03         IN A 10.31.1.93
cam-01         IN A 10.31.2.30
cam-02         IN A 10.31.2.31
cam-03         IN A 10.31.2.32
cam-04         300 IN A 10.31.2.33
cam-05         IN A 10.31.2.34
cam-06         IN A 10.31.2.35
cam-07         IN A 10.31.2.36
cam-08         IN A 10.31.2.37
cam-09         IN A 10.31.2.38
cam-10         IN A 10.31.2.39
$GENERATE 100-180 dhcp-$ A 10.31.1.$

$ORIGIN sko.ykf.internal.
pos-sko-01     IN A 10.32.1.21
pos-sko-02     IN A 10.32.1.22
pos-sko-03     IN A 10.32.1.23
pos-sko-04     IN A 10.32.1.24
infotavle      IN A 10.32.1.27
$GENERATE 100-170 dhcp-$ A 10.32.1.$

$ORIGIN nes.ykf.internal.
pos-nes-01     IN A 10.33.1.21
pos-nes-02     IN A 10.33.1.22
pos-nes-03     IN A 10.33.1.23
pos-nes-04     IN A 10.33.1.24
kiosk-nes-01   IN A 10.33.1.30
$GENERATE 100-180 dhcp-$ A 10.33.1.$
