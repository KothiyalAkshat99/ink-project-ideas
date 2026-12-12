# Newsroom system: wire import format (version 2, from 1 June 2026)

Version 2 is version 1 with these changes:

- New field `schema`: the integer 2. Files without it are read as version 1 until 31 August 2026.
- `photos` is removed. Agency pictures now go straight into the picture library (DAM), which keeps their
  captions and credits and updates them when an agency re-captions a picture.
- New field `pictureRefs`: array of the picture guids that belong to the story (the DAM links them), in the order
  the agency lists them. Empty array if none.

Everything else is unchanged. Files already in `outbox/` should be rewritten in version 2 before 31 August.
