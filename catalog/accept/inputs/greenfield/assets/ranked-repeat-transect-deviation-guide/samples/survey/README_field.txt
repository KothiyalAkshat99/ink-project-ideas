Transect survey 2026 -- notes for the data (M. Buchanan)

* Handhelds: Garmin GPSMAP 67, track log interval 1 s, WGS84. Download with BaseCamp / Garmin Express as GPX.
* Transect lines are in transects.csv: markers M0 (start cairn) to M5 (end cairn) every 100 m, WGS84 from the park GIS.
  Some lines bend at a marker. Work in UTM zone 30N (EPSG:32630), metres.
* "Along" = metres from M0 along the line, whichever way the surveyor walked. "Offset" = metres from the line,
  + to the right when looking from M0 towards M5, - to the left.
* Corridor: 10 m either side. A drift is a stretch more than 10 m off line for more than 20 m along it.
* Quadrat stops every 50 m (Q01 at 50 m ... Q09 at 450 m). Surveyors mark a waypoint at each quadrat, named
  T14Q03 etc. Two quadrats at one stop are a and b (T14Q05a, T14Q05b).
* GPS quality: the 67 writes <sat> and <hdop> per point. Survey manual: hdop over 4 or fewer than 5 satellites
  = position not trusted (under the crags on T22 this happens a lot).
* Signal: when the unit loses the sky it writes nothing; sometimes it starts a new track segment afterwards.
