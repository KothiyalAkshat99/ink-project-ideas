PROGRAM AlarmHorn
(* Alarm with acknowledge: horn until ack; lamp flashes until ack, steady after, off when the alarm clears. *)
VAR
    AlarmIn AT %IX1.0 : BOOL;
    AckPb   AT %IX1.1 : BOOL;
    Horn    AT %QX1.0 : BOOL;
    Lamp    AT %QX1.1 : BOOL;
    Edge : R_TRIG;
    Blink : TON;
    BlinkOn : BOOL;
    Acked : BOOL;
END_VAR
Edge(CLK := AlarmIn);
IF Edge.Q THEN Acked := FALSE; END_IF;
IF AckPb AND AlarmIn THEN Acked := TRUE; END_IF;
Blink(IN := NOT Blink.Q, PT := T#250MS);
IF Blink.Q THEN BlinkOn := NOT BlinkOn; END_IF;
Horn := AlarmIn AND NOT Acked;
Lamp := AlarmIn AND (Acked OR BlinkOn);
END_PROGRAM
