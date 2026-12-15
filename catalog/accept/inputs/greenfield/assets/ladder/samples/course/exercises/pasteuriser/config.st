CONFIGURATION DairyKit
    RESOURCE Kit ON TrainerPLC
        TASK Fast(INTERVAL := T#10MS, PRIORITY := 1);
        TASK Slow(INTERVAL := T#100MS, PRIORITY := 2);
        PROGRAM Tube WITH Fast : HoldingTube;
        PROGRAM Panel WITH Slow : PanelTrend;
    END_RESOURCE
END_CONFIGURATION
