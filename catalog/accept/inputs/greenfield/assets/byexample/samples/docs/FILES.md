# The export of the phone system

- Separated by `;` and not by `,`. Find out by yourself: what stands in the first line more often.
- Letters are Windows-1252 and not UTF-8. A file that is correct UTF-8 is UTF-8, everything else is Windows-1252.
- Lines end with CR LF. Some files begin with a BOM.
- Cells in `"..."` can have the separator, line ends and `""` in them.

What comes out must be the same file, byte by byte, except for the cells of the one column: same separator, letters, line ends, BOM, quotation marks where there were some, the missing line end at the very end if it is missing.
A cell that I get filled has quotation marks only if it needs them (separator, quotation mark or line end in it). A sign that does not exist in Windows-1252 is written as `?` and the line at the end says `lost 3 signs`.
