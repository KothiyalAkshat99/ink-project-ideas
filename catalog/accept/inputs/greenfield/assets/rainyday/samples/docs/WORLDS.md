# Whose inflation

What Nico and I argue about is not the plan, it is the world around it. So the world gets its own files, in a folder `worlds/` next to the plan, one per opinion:

    # worlds/nico.world
    prices 1,2%
    dollar 1.480 pesos +0,5%
    uva 1.612,35

A world has the lines `prices`, `dollar` and `uva` of PRICES.md, DOLLARS.md and UVA.md, and month by month, for what is already known or what the newspaper says:

    2027-01 prices 2,4%
    2027-02 prices 3,1%

A line for one month counts for that month only, whatever the other lines say.

Every command takes `--world NAME`. Then the plan's own `prices`, `dollar` and `uva` lines do not count, all of them come from the world (what it does not say is not there). An idea's `set prices` and `set dollar` change the world they are tried in; `set prices P% from M` also goes over the single months from M on. Without `--world` old plans with
their own lines go on as before.

A world that does not exist: `no world called NAME`, exit 1.
