# Migrasi kedua: tanggal (Arif, Desember 2025)

The platform team is next moving dates, and money after that. Old fmtDate(d, zone?) formatted in WIB unless a zone
code was given; formatDate(d, { timeZone }) needs an explicit IANA zone:
  fmtDate(d)          -> formatDate(d, { timeZone: 'Asia/Jakarta' })
  fmtDate(d, 'WIB')   -> formatDate(d, { timeZone: 'Asia/Jakarta' })
  fmtDate(d, 'WITA')  -> formatDate(d, { timeZone: 'Asia/Makassar' })
  fmtDate(d, 'WIT')   -> formatDate(d, { timeZone: 'Asia/Jayapura' })
(R12; the import maps fmtDate -> formatDate). Two more migrations are planned, so the old-to-new mapping should be
data the tool reads, not more special cases in the code.
