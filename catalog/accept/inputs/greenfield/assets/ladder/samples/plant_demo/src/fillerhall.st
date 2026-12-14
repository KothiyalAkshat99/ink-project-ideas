PROGRAM FillerHall
VAR
    S01 : Station01;
    S02 : Station02;
    S03 : Station03;
    S04 : Station04;
    S05 : Station05;
    S06 : Station06;
    In0 AT %IX6.0 : BOOL;
    In1 AT %IX6.1 : BOOL;
    In2 AT %IX6.2 : BOOL;
    In3 AT %IX6.3 : BOOL;
    In4 AT %IX6.4 : BOOL;
    In5 AT %IX6.5 : BOOL;
    Master AT %IX9.0 : BOOL;
    AlarmOut AT %QX6.0 : BOOL;
    BusyOut AT %QX6.1 : BOOL;
END_VAR
S01(Enable := Master, Sensor := In0);
S02(Enable := Master, Sensor := In1);
S03(Enable := Master, Sensor := In2);
S04(Enable := Master, Sensor := In3);
S05(Enable := Master, Sensor := In4);
S06(Enable := Master, Sensor := In5);
AlarmOut := S01.Alarm OR S02.Alarm OR S03.Alarm OR S04.Alarm OR S05.Alarm OR S06.Alarm;
BusyOut := S01.Busy OR S02.Busy OR S03.Busy OR S04.Busy OR S05.Busy OR S06.Busy;
END_PROGRAM
