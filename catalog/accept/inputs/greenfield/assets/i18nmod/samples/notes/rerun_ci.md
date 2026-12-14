# Rerun dari CI (Arif, Oktober 2025)

The migration runs package by package over weeks while people keep merging old-API code. CI reruns i18nmod on every
merge; a full run parses all 5,000 files. Rerun must only re-analyse what changed: files whose content changed (not
their timestamp: CI checks out fresh, every mtime is new), and the files whose result depends on a changed file
(files importing a changed barrel). --stats prints the number of files parsed.
