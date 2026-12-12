# Kestrel Wire Service — NewsML-G2 delivery guide for subscribers (revision 2.3, October 2025)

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
