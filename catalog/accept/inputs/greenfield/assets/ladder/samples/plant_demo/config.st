CONFIGURATION BottlingHall
    RESOURCE Kit ON TrainerPLC
        TASK Main(INTERVAL := T#10MS, PRIORITY := 1);
        PROGRAM P0 WITH Main : FillerHall;
        PROGRAM P1 WITH Main : CapperHall;
        PROGRAM P2 WITH Main : PackHall;
    END_RESOURCE
END_CONFIGURATION
