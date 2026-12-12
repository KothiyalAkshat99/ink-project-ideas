# Documents and notes placed next to the wiredesk project (own work, CC0). Agencies, people and the publisher are
# fictional. Timelines are check-time inputs (check_inputs/timelines/), never staged.

KESTREL_GUIDE = """# Kestrel Wire Service — NewsML-G2 delivery guide for subscribers (revision 2.3, October 2025)

Delivery: SFTP push into the subscriber's drop folder, one newsItem per file, UTF-8 unless the XML declaration says
otherwise (a few legacy desks still emit ISO-8859-1). File names are informational only.

## Identity and versions
- `newsItem/@guid` identifies a story for its whole life (`urn:newsml:kestrelwire.example:<yyyymmdd>:<item id>`).
- `@version` starts at 1 and increases with every new version (updates, writethrus, corrections, kills).
  Versions can arrive out of order when our two send queues are busy. The highest version you have is the current one.
- A version number is never reused for different content.

## itemMeta
- `itemClass`: `ninat:text` for stories, `ninat:picture` for pictures (picture items carry a caption in
  `contentMeta/description[@role='drol:caption']` and a `creditline`; the JPEG itself is sent to your picture feed).
- `pubStatus`: `stat:usable`, `stat:withheld` (do not use until a later usable version), `stat:canceled` (KILL:
  remove from every platform).
- `embargoed`: the story must not be published before this instant. When a later version has no `embargoed`, the
  embargo is lifted.
- `signal qcode="sig:correction"`: this version corrects an error; `edNote` says what.
- `edNote`: message to editors, never for publication.
- `link rel="irel:associatedWith"`: a picture item that belongs to the story (`residref` = the picture's guid).
  Pictures may arrive before or after the story.

## contentMeta
`urgency` 1 (flash) … 8; `slugline`; `headline`; `by`; `dateline`; `subject` (IPTC Media Topics, `medtop:` qcodes).
Flashes (urgency 1) usually have a headline and no body.

## Body
`contentSet/inlineXML` holds XHTML: paragraphs in `p`, occasional sub-headings in `h2`, inline `b`/`i`.

## Times
All times are UTC (`Z`).
"""

KESTREL_24 = """# Kestrel Wire Service — delivery guide revision 2.4: changes (March 2026)

From 23 March 2026 our new editorial system emits times with the desk's local offset instead of `Z`
(for example `2026-03-29T03:00:00+01:00` from London, `+02:00` from our Brussels desk in summer).
Both forms are valid ISO 8601 and denote an exact instant.

A small number of items from the Brussels desk were sent without any offset during the switch-over
(e.g. `2026-03-29T08:00:00`). Times without an offset are UTC, as they always were.

No other changes.
"""

NORTHGATE_GUIDE = """NORTHGATE NEWS SERVICE (NGS) -- TEXT WIRE FORMAT FOR SUBSCRIBERS (ISSUE 7, 2019)
================================================================================

The NGS text service follows the old ANPA 1312 layout. One story per file, ISO-8859-1 (Latin-1).

  SYN SYN SOH  (0x16 0x16 0x01)
  header line, CR LF
  STX (0x02)
  text lines, each ending CR LF, wrapped at 69 columns
  ETX (0x03)

HEADER LINE (space separated)
  NGSnnnn  story number (cycles 0001-9999)
  p        priority: f flash, b bulletin, u urgent, r routine, d deferred
  c        category: a general news, f financial, s sport, p politics, e entertainment,
           w weather, l labour and industry
  keyword  story keyword, e.g. BC-RAIL-STRIKE, plus an optional suffix:
             -1stLd-Writethru, -2ndLd-Writethru, ...  a new lead replacing the whole story
             -CORRECTION                                corrects the story with that keyword
             -KILL                                      withdraw the story with that keyword
  wwww     word count
  mm-dd    date, UK local
  hhmm     time, UK local

A keyword identifies a story for that day. NGS reuses keywords: the same keyword on another day without a
suffix is a NEW story. Writethrus, corrections and kills refer to the latest story with that keyword sent in
the previous 24 hours.

TEXT
  ^Headline<                     first line, between ^ and <
  HOLD FOR RELEASE hhmm [GMT|BST] WEEKDAY MONTH DAY<
                                 optional embargo line; times are UK local time, the zone is often omitted
  By Name, Title<                optional byline
     paragraphs start with three spaces; continuation lines do not
     the first paragraph starts with the dateline:  CITY, Month Day (NGS) -
  NGS mm-dd-yy hhmmZZZ<          trailer line (time sent), not part of the story

Mapping suggested to subscribers using IPTC codes:
  priority f=1 b=2 u=3 r=4 d=5 (urgency)
  category f=medtop:04000000 s=medtop:15000000 p=medtop:11000000 e=medtop:01000000
           w=medtop:17000000 l=medtop:09000000, a = no subject
"""

OSTRA_GUIDE = """# Ostra Presse — English and French wire in NewsML-G2 (subscriber note, 2021)

Ostra Presse (Brussels) delivers NewsML-G2 2.25 items, one per file: `OPX_<item id>_v<version>.xml`.

- Elements are written with the `nar:` namespace prefix (same NewsML-G2 namespace as other agencies).
- Every story is sent in French (`xml:lang="fr-BE"`, item ids `OPX-FR-…`) and, for international stories, in English
  (`xml:lang="en"`, `OPX-EN-…`). The two language versions are separate items.
- Subjects use Ostra's own scheme (`opx:` qcodes, catalogue `ostra-catalog-2019.xml`), not IPTC Media Topics.
  The subscriber mapping table is in `ostra-codes.csv`. Codes are occasionally added before the table is updated.
- The body is NITF (`inlineXML contenttype="application/nitf+xml"`, paragraphs in `body.content/p`).
- Times carry the Brussels offset (`+01:00` in winter, `+02:00` in summer). Versions, embargoes, withholds and
  kills work as in the NewsML-G2 standard.
"""

IMPORT_V1 = """# Newsroom system: wire import format (version 1)

The newsroom system imports wire stories from a watched folder (`outbox/`). One UTF-8 JSON file per story,
named `<AGENCY>_<item id>.json` (e.g. `KWS_KW0401.json`). Writing a newer version of a story replaces the file; the
newsroom system re-imports it. Write files atomically (temporary name, then rename): the importer picks up anything
that appears in the folder. Deleting a file pulls the story from the desks' queues.

| field | type | meaning |
|---|---|---|
| agency | string | agency code: KWS, NGS, OPX |
| item | string | the agency's item id |
| guid | string | the agency's global id (NewsML guid, or a made-up id for text wires) |
| version | integer | the agency's version |
| status | string | `usable` (only usable stories are written) |
| received | string | when it reached us, UTC, ISO 8601 with `Z` |
| versionCreated | string | the agency's time, UTC, ISO 8601 with `Z` |
| urgency | integer | 1 (flash) … 8 |
| slugline | string | |
| headline | string | plain text |
| byline | string | plain text, empty if none |
| dateline | string | place, upper case |
| subjects | array of string | IPTC Media Topic qcodes (`medtop:…`) |
| desk | string | target desk; `news` if not routed |
| body | array of string | paragraphs as plain text (no markup), in order |
| embargo | string or null | the embargo that applied, UTC, ISO 8601 with `Z` |
| correction | boolean | true if this version is a correction |
| edNote | string or null | the agency's note to editors |
| photos | array | `{ref, caption, credit}` for pictures belonging to the story (`ref` = picture guid) |

Unknown fields are ignored by the importer.
"""

IMPORT_V2 = """# Newsroom system: wire import format (version 2, from 1 June 2026)

Version 2 is version 1 with these changes:

- New field `schema`: the integer 2. Files without it are read as version 1 until 31 August 2026.
- `photos` is removed. Agency pictures now go straight into the picture library (DAM), which keeps their
  captions and credits and updates them when an agency re-captions a picture.
- New field `pictureRefs`: array of the picture guids that belong to the story (the DAM links them), in the order
  the agency lists them. Empty array if none.

Everything else is unchanged. Files already in `outbox/` should be rewritten in version 2 before 31 August.
"""

DESKS_YAML = """# Desk routing for wire copy (agreed at the morning conference, March 2026).
# A story goes to the FIRST desk below that has one of its subjects, or a broader topic of one of its
# subjects (see docs/iptc-mediatopics.csv). Otherwise it goes to the default desk.
desks:
  - name: sport
    topics: [medtop:15000000]
  - name: business
    topics: [medtop:04000000]
  - name: politics
    topics: [medtop:11000000]
  - name: health
    topics: [medtop:07000000]
default: news
"""

NIGHT_DESK_0305 = """From: night desk (Kerry)
To: Joel
Subject: Kestrel outage last night
Date: Thu, 5 Mar 2026 06:48

Joel,

Kestrel went down at about 02:10 and came back at 03:30. When it came back it re-sent everything it had sent
us on Wednesday, then carried on with new stuff. We ended up with Wednesday's stories in the queue twice, and the
county cricket story had a different headline the second time round (Kestrel say that was their mistake, the
first one is right).

Also: while they were catching up, two files sat in the folder half written for a while. One of them came good,
the other one never did and Kestrel re-sent it later under a new version. Can wiredesk cope with that without
us babysitting it? Copies of what the old archive script saw are in captures/kestrel/2026-03-05-*.

And I had to restart the box at 04:00 because of the updates. Nothing should come through twice after a restart.

Kerry
"""

EMBARGO_POLICY = """Embargo and kill handling -- night desk procedure (agreed with the editor, March 2026)

1. Embargoed copy never reaches the desks before the embargo time. It waits in wiredesk and appears in the
   newsroom system at the embargo time, not before.
2. If the agency lifts the embargo (a new version without one), the story can go straight away.
3. If the embargo time has already passed when the story arrives, it goes straight away.
4. KILL: the story comes out of the newsroom system at once, and the night editor gets a notice that says which
   story, what the agency said, and whether we had already put it out (and when). A killed story that was still
   under embargo never goes out.
5. WITHHOLD: as a kill, but temporary; the story comes back when the agency sends a usable version.
6. CORRECTIONS replace the story and are marked so the subs see it was a correction and why.
"""

CLOCKS_NOTE = """From: night desk (Kerry)
To: Joel
Subject: clocks weekend
Date: Mon, 30 Mar 2026 07:02

Joel,

Weekend notes, as promised.

- The held list showed every embargo in GMT/Z all weekend, so on Sunday nobody on the desk was sure whether
  "02:00" meant our 02:00 or not. Could it show our local time with GMT/BST next to it? Keep the UTC too.
- Northgate sent a pensions story "HOLD FOR RELEASE 0130 SUNDAY MARCH 29" with no zone. 01:30 didn't exist on
  Sunday morning (clocks jumped from 01:00 to 02:00). We guessed. We must never put a story out early, so if a time
  could mean two things, use the later one and flag it on the held list so somebody looks.
- Same with their "0130 SUNDAY OCTOBER 25" clocks feature: that hour happens twice in October.
- Kestrel's items are now coming with +01:00 and +02:00 on them (their guide 2.4 note is in docs/), and one or two
  with no offset at all.

All the weekend's files are in captures/weekend-2026-03-28/.

Kerry
"""

TIMELINES = {
 "s3_resend.tl": """# time (UTC)          step    agency   files (relative to captures/)
2026-03-04T18:00:00Z ingest kestrel kestrel/2026-03-04
2026-03-05T03:40:00Z ingest kestrel kestrel/2026-03-05-resend
""",
 "s3_partial.tl": """2026-03-05T03:12:07Z ingest kestrel kestrel/2026-03-05-partial/snap-031207
2026-03-05T03:12:41Z ingest kestrel kestrel/2026-03-05-partial/snap-031241
2026-03-05T03:23:00Z ingest kestrel kestrel/2026-03-05-partial/snap-032300
""",
 "s3_partial_early.tl": """2026-03-05T03:12:07Z ingest kestrel kestrel/2026-03-05-partial/snap-031207
""",
 "s4_before_midnight.tl": """2026-03-09T15:20:00Z ingest kestrel kestrel/2026-03-09/a
2026-03-09T17:05:00Z ingest kestrel kestrel/2026-03-09/b
2026-03-09T23:59:00Z release
""",
 "s4_full.tl": """2026-03-09T15:20:00Z ingest kestrel kestrel/2026-03-09/a
2026-03-09T17:05:00Z ingest kestrel kestrel/2026-03-09/b
2026-03-09T23:59:00Z release
2026-03-10T00:01:30Z release
2026-03-10T08:15:00Z ingest kestrel kestrel/2026-03-10
2026-03-10T08:16:00Z release
""",
 "s4_after_first_release.tl": """2026-03-09T15:20:00Z ingest kestrel kestrel/2026-03-09/a
2026-03-09T17:05:00Z ingest kestrel kestrel/2026-03-09/b
2026-03-10T00:01:30Z release
""",
 "s5_pictures.tl": """2026-03-12T09:00:00Z ingest kestrel kestrel/2026-03-12/a
2026-03-12T09:20:00Z ingest kestrel kestrel/2026-03-12/b
""",
 "s6_before_release.tl": """2026-03-16T14:00:00Z ingest northgate northgate/2026-03-16
2026-03-16T23:59:00Z release
""",
 "s6_full.tl": """2026-03-16T14:00:00Z ingest northgate northgate/2026-03-16
2026-03-17T00:02:00Z release
2026-03-17T06:10:00Z ingest northgate northgate/2026-03-17
""",
 "s7_held_1730.tl": """2026-03-28T17:00:00Z ingest kestrel weekend-2026-03-28/kestrel
2026-03-28T17:00:30Z ingest northgate weekend-2026-03-28/northgate
2026-03-28T17:30:00Z release
""",
 "s7_0045.tl": """2026-03-28T17:00:00Z ingest kestrel weekend-2026-03-28/kestrel
2026-03-28T17:00:30Z ingest northgate weekend-2026-03-28/northgate
2026-03-28T23:40:00Z release
2026-03-29T00:45:00Z release
""",
 "s7_0135.tl": """2026-03-28T17:00:00Z ingest kestrel weekend-2026-03-28/kestrel
2026-03-28T17:00:30Z ingest northgate weekend-2026-03-28/northgate
2026-03-29T01:35:00Z release
""",
 "s7_0730.tl": """2026-03-28T17:00:00Z ingest kestrel weekend-2026-03-28/kestrel
2026-03-28T17:00:30Z ingest northgate weekend-2026-03-28/northgate
2026-03-29T02:01:00Z release
2026-03-29T07:30:00Z release
""",
 "s7_monday.tl": """2026-03-28T17:00:00Z ingest kestrel weekend-2026-03-28/kestrel
2026-03-28T17:00:30Z ingest northgate weekend-2026-03-28/northgate
2026-03-30T00:00:00Z release
""",
 "s8_kestrel_first.tl": """2026-04-14T09:30:00Z ingest kestrel kestrel/2026-04-14
2026-04-14T10:30:00Z ingest ostra ostra/2026-04-14
""",
 "s8_ostra_first.tl": """2026-04-14T10:30:00Z ingest ostra ostra/2026-04-14
2026-04-14T10:45:00Z ingest kestrel kestrel/2026-04-14
""",
}
