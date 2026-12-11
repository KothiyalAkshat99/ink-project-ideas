Rules for wardshift (Aoife, GIS)

All layers are ITM (EPSG:2157), metres. A draft with no .prj is ITM unless the consultant says otherwise;
report it as unknown and carry on only when told it is ITM.
A parcel's area in a layer is the ward holding the largest part of it. Pieces under 0.01 m2 are numerical
noise. A parcel is split when it has pieces in more than one ward.
Electors: the 2026 register count at each address point, counted with the parcel the point is in; points in
parcels without an id are counted by location.
Quota: total electors / 6; deviation = (electors - quota) / quota.
Topology: the final set must cover the district (the union of the current areas) exactly: report gaps and
overlaps with their area and centre.
Corrections: a parcel whose id and geometry are unchanged keeps its earlier result (reused); changed or new
parcels are recomputed; a parcel id that no longer exists is dropped.
