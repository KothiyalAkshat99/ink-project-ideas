# 11. What the panels really give

After eleven months I have readings, one line per minute: `minute,light,sun,load,percent`. `light` is what the little reference cell says the panels should give in watts when clean. `sun` is what they gave. `percent` is the battery, from its own meter, rounded to a tenth. ZESA was cut off at the main switch for the test.

`sunhoard learn HOUSE READINGS` prints

    panels give 91% of what they should
    battery holds 4410 Wh of 5120

1. Panels: only minutes with light of at least 100 count, and not those in which the battery was at 97.0 or more (then the charger holds back). The meter hangs sometimes and gives nonsense: `sun` 0 with much light, or ten times too much. There are some of those, not many. They must not move the result.
2. Battery: between two moments the percent says how much went in or out, and sun and load say how much it was. `stays` from the battery file. Minutes with a line missing or nonsense in between are no good for this.

I will accept 2 in 100 more or less for the panels, 4 in 100 for the battery.
