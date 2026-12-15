PROGRAM PackHall
VAR
    S11 : Station11;
    S12 : Station12;
    S13 : Station13;
    S14 : Station14;
    S15 : Station15;
    S16 : Station16;
    In0 AT %IX8.0 : BOOL;
    In1 AT %IX8.1 : BOOL;
    In2 AT %IX8.2 : BOOL;
    In3 AT %IX8.3 : BOOL;
    In4 AT %IX8.4 : BOOL;
    In5 AT %IX8.5 : BOOL;
    Master AT %IX9.2 : BOOL;
    AlarmOut AT %QX8.0 : BOOL;
    BusyOut AT %QX8.1 : BOOL;
END_VAR
S11(Enable := Master, Sensor := In0);
S12(Enable := Master, Sensor := In1);
S13(Enable := Master, Sensor := In2);
S14(Enable := Master, Sensor := In3);
S15(Enable := Master, Sensor := In4);
S16(Enable := Master, Sensor := In5);
AlarmOut := S11.Alarm OR S12.Alarm OR S13.Alarm OR S14.Alarm OR S15.Alarm OR S16.Alarm;
BusyOut := S11.Busy OR S12.Busy OR S13.Busy OR S14.Busy OR S15.Busy OR S16.Busy;
END_PROGRAM
