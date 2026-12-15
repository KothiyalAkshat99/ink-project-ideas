# Profils de marche - notes de travail (Léa)

Agreed with the accessibility committee (CCA) in October; English because the regional report is in English.

## Walking network (what counts as walkable)
- Ways with highway = footway, pedestrian, path, steps, living_street, residential, service, unclassified,
  tertiary, secondary, primary, their _link roads, track; cycleway only with foot=yes|designated|permissive.
- Left out: area=yes; foot=no; access=no|private unless foot= allows it; roads whose sidewalks are drawn
  separately (sidewalk=separate or sidewalk:both=separate) - the sidewalks are walked instead.
- A graph node is a way end, or a node shared by two walkable ways (or used twice by one way).
  An edge runs between two consecutive graph nodes along a way.
- Lengths are great-circle (haversine, R = 6,371,008.8 m).

## Walker
- 1.2 m/s on everything walkable, 0.6 m/s on steps.
- 10 minutes = 600 s, a node is inside if its time is at most 600 s.

## Wheelchair user
- 1.0 m/s.
- No steps, unless the steps are tagged ramp:wheelchair=yes (then 1.0 m/s over the steps' length).
- No way tagged wheelchair=no.
- Slopes: a way with a numeric incline over 6 % (either sign) is out if the whole way is longer than 15 m;
  short steep bits (landings, driveway ramps) are fine. incline=up/down without a number: no information.
- Crossings: a crossing way (footway=crossing) with any kerb=raised node is out.
- Cycle barriers, kissing gates, stiles and turnstiles on a path put that path out.

## Open questions
- Half the crossings on the Plateau have no kerb tag at all. For now: assume fine.
- Gates of the parc des Tilleuls: opening hours added by the parks service in December.

## Gates with opening hours (how I read them)
- A gate (barrier=gate with opening_hours) can be passed only if it is open at the moment you reach it
  (departure + time walked so far); no waiting. Departure is a local date and time (2026-12-15T18:47).
- Forms the parks service uses: day ranges with times (Mo-Su 07:30-19:00), month ranges in front
  (Oct-Mar ...; Apr-Sep ...), several rules joined by '; ' - a later rule replaces the earlier ones for
  the days it names. Start included, end excluded; any day or month not covered is closed.
- Without a departure time, gates count as open.
