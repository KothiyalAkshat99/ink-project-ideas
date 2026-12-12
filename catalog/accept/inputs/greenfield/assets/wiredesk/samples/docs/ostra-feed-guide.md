# Ostra Presse — English and French wire in NewsML-G2 (subscriber note, 2021)

Ostra Presse (Brussels) delivers NewsML-G2 2.25 items, one per file: `OPX_<item id>_v<version>.xml`.

- Elements are written with the `nar:` namespace prefix (same NewsML-G2 namespace as other agencies).
- Every story is sent in French (`xml:lang="fr-BE"`, item ids `OPX-FR-…`) and, for international stories, in English
  (`xml:lang="en"`, `OPX-EN-…`). The two language versions are separate items.
- Subjects use Ostra's own scheme (`opx:` qcodes, catalogue `ostra-catalog-2019.xml`), not IPTC Media Topics.
  The subscriber mapping table is in `ostra-codes.csv`. Codes are occasionally added before the table is updated.
- The body is NITF (`inlineXML contenttype="application/nitf+xml"`, paragraphs in `body.content/p`).
- Times carry the Brussels offset (`+01:00` in winter, `+02:00` in summer). Versions, embargoes, withholds and
  kills work as in the NewsML-G2 standard.
