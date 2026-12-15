# AQUA-INV occurrence register - column mapping for the IPT (from the collection manager)

One row per released vial. Terms in this order:
- occurrenceID: urn:catalog:MZRS:AQUA-INV:<vial code>
- catalogNumber: the vial code
- institutionCode: MZRS; collectionCode: AQUA-INV; basisOfRecord: PreservedSpecimen
- eventID
- eventDate: Chile local time with its offset, the time of the event's first note
- year, month, day
- country: Chile; countryCode: CL; stateProvince: Los Ríos
- locality: the stream name
- decimalLatitude, decimalLongitude: the first note's GPS, 5 decimals; geodeticDatum: WGS84
- coordinateUncertaintyInMeters: the GPS accuracy, rounded up
- minimumDepthInMeters, maximumDepthInMeters: the event's depth
- samplingProtocol, recordedBy
- scientificName, taxonRank (from the vial letter); kingdom: Animalia
- fieldNumber: the note ids, separated by " | "
Vials that cannot be resolved do not go in; they go to their own list with the reason.
