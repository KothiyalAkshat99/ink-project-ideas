PROGRAM CapperHall
VAR
    S06 : Station06;
    S07 : Station07;
    S08 : Station08;
    S09 : Station09;
    S10 : Station10;
    S11 : Station11;
    In0 AT %IX7.0 : BOOL;
    In1 AT %IX7.1 : BOOL;
    In2 AT %IX7.2 : BOOL;
    In3 AT %IX7.3 : BOOL;
    In4 AT %IX7.4 : BOOL;
    In5 AT %IX7.5 : BOOL;
    Master AT %IX9.1 : BOOL;
    AlarmOut AT %QX7.0 : BOOL;
    BusyOut AT %QX7.1 : BOOL;
END_VAR
S06(Enable := Master, Sensor := In0);
S07(Enable := Master, Sensor := In1);
S08(Enable := Master, Sensor := In2);
S09(Enable := Master, Sensor := In3);
S10(Enable := Master, Sensor := In4);
S11(Enable := Master, Sensor := In5);
AlarmOut := S06.Alarm OR S07.Alarm OR S08.Alarm OR S09.Alarm OR S10.Alarm OR S11.Alarm;
BusyOut := S06.Busy OR S07.Busy OR S08.Busy OR S09.Busy OR S10.Busy OR S11.Busy;
END_PROGRAM
