# Shared cook cache, entry format v1 (Mathieu Roy, for the team drive)

The cache is a folder (the team drive; --cache DIR). One file per cooked result:
  DIR/<key[0:2]>/<key>.ckh   where key = SHA-256 hex of this UTF-8 text:
    cookhouse-key v1\n
    kind=<mesh|lod|texture|material|level|strings>\n
    platform=<pc|handheld>\n
    source=<SHA-256 hex of the source file's bytes>\n
    dep=<16-hex id>\n        one line per dependency id, in the order they appear in the cooked file
    locale=<locale>\n        string tables only
Entry: "CKH1", u32 payload length, payload (the cooked file), 32-byte SHA-256 of the payload.
A cook looks the key up first; on a hit it writes the payload as the output without cooking. Several people and
machines share the folder.
