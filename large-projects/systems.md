# Systems and developer tools

Original long-horizon plans for the two kept projects. The current versions are the cards in `catalog/accept/`.

## 33. Audio DSP language and compiler

An instrument developer writes signal-processing programs and hears changes while notes are playing.

**Engineering depth.** Sample-rate semantics, stateful feedback, code generation, real-time allocation, and hot reload constrain the language.

**Milestones** — [Language and evaluator](#331-language-and-evaluator) · [Signal graphs and modules](#332-signal-graphs-and-modules) · [Compiler backend](#333-compiler-backend) · [Control events](#334-control-events) · [Live replacement](#335-live-replacement) · [Spectral processing](#336-spectral-processing) · [Polyphonic voice allocation](#337-polyphonic-voice-allocation) · [Patch diagnostics](#338-patch-diagnostics) · [Native host integration](#339-native-host-integration) · [Patch library evolution](#3310-patch-library-evolution)

### 33.1 Language and evaluator

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let me describe a little oscillator and hear what the program means. | Evaluate a known sinusoid and a one-sample delay. Compare frequency and the first output samples against a small numerical reference. |
| 2 | If the opening check passes | Let me hear a parameter change in a running oscillator. | Check measured frequency before and after a pitch change. |
| 2 | If the note changes pitch with block size | Keep oscillator state continuous across block boundaries. | Compare frequency and phase across two block-size choices. |
| 3 | Pitch responds correctly to a parameter edit | Make a feedback path’s delay understandable. | Send an impulse and locate echoes at known sample offsets. |
| 4 | A feedback delay is measurable | Point to the expression that has an invalid channel count. | Connect mono and stereo under an unsupported operation. |
| 5 | Invalid channel counts point to the expression | Reopen a patch with the same starting state. | Compare the first block of a deterministic oscillator. |
| 6 | The turn-five check passes | Can I audition a literal gain change? | Halve a constant-gain patch. Output amplitude halves. |
| 7 | Output amplitude halves | What happens if we set gain to zero? | Set gain to zero. Finite input renders silence. |
| 7 | If the turn-six result differs | Can we trace what happens when we halve a constant-gain patch? I expected this result — output amplitude halves. | Keep the original input and rerun the smallest failing step after the repair. Confirm that output amplitude halves. |
| 8 | Finite input renders silence | Can we restore unity? | Restore unity. Output matches the original sample values. |
| 9 | Output matches the original sample values | Let’s keep a regression for the turn-four change alongside this case. It should catch a change where we restore unity and lose the expected result. | On the earlier fixture, repeat the turn-four check. Connect mono and stereo under an unsupported operation. Then use the newer fixture to restore unity and confirm that output matches the original sample values. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a three-level gain patch with known reference samples. | Have a second reviewer replay turns six through eight from the same starting state. Use the handoff to verify all three observations — output amplitude halves, finite input renders silence, and output matches the original sample values. |

### 33.2 Signal graphs and modules

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let me reuse a small filter inside a larger instrument. | Instantiate two copies with independent state and feed an impulse to one. Inspect both output buffers and verify only the excited copy responds. |
| 2 | If the opening check passes | Give each copy its own controls. | Change cutoff in one and compare both outputs. |
| 2 | If one filter hears the other instance’s impulse | Keep module state private to its instance. | Excite one copy and check silence in the other. |
| 3 | Both filter copies have independent state | Explain a feedback loop with no delay. | Form an algebraic cycle and inspect the source locations. |
| 4 | The invalid cycle has a useful explanation | Keep module names clear through nesting. | Inspect a parameter in two identically named child instances. |
| 5 | Nested instance names are distinguishable | Save the graph and render the impulse again. | Compare sample count, channel order and both impulse responses. |
| 6 | The turn-five check passes | Can two patch instances keep independent delay memory? | Feed an impulse to one delay instance. Only its output rings. |
| 7 | Only its output rings | Help me swap input connections. | Swap input connections. Later input excites the other instance. |
| 7 | If the turn-six result differs | Can we trace what happens when we feed an impulse to one delay instance? I expected this result — only its output rings. | Record the discrepancy and retry the same steps after the fix. Confirm that only its output rings. |
| 8 | Later input excites the other instance | Next I want to clear one instance. | Clear one instance. The other retains its pending tail. |
| 9 | The other retains its pending tail | Can we compare the turn-five example with what happens when we clear one instance? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Compare sample count, channel order and both impulse responses. Then use the newer fixture to clear one instance and confirm that the other retains its pending tail. |
| 10 | Both the earlier workflow and the turn-eight case pass | Show which delay instance owns each impulse tail. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — only its output rings, later input excites the other instance, and the other retains its pending tail. |

### 33.3 Compiler backend

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Make a larger patch run efficiently while keeping the sound I designed. | Compile the same stateful filter and compare output with the interpreter on impulses, silence, and several block sizes. |
| 2 | If the opening check passes | Show where interpreted and compiled outputs first disagree. | Compare a fixed input stream sample by sample. |
| 2 | If compiled output has an extra sample of delay | Align the evaluator and compiler on the first impulse. | Compare the first differing sample across several block sizes. |
| 3 | The first differing sample can be localized | Keep state across odd block sizes. | Render the same filter in blocks of 1, 63 and 256. |
| 4 | Different block boundaries preserve state | Make optimizations individually comparable. | Toggle one optimization and inspect timing and numerical tolerance. |
| 5 | One optimization can be measured in isolation | Export a standalone offline render. | Reopen its output and compare rate, duration and waveform with the evaluator. |
| 6 | The turn-five check passes | Can I compare compiler output with the evaluator? | Render a fixed impulse through both paths. Samples agree within stated precision. |
| 7 | Samples agree within stated precision | Can we change block size? | Change block size. Output length and event order stay fixed. |
| 7 | If the turn-six result differs | Can we trace what happens when we render a fixed impulse through both paths? I expected this result — samples agree within stated precision. | Repeat the turn-six test from its starting state. Confirm that samples agree within stated precision. |
| 8 | Output length and event order stay fixed | I’d also like to add a constant-foldable expression. | Add a constant-foldable expression. Evaluated and compiled results still agree. |
| 9 | Evaluated and compiled results still agree | Can we keep a regression case for what happens when we add a constant-foldable expression? I’d like it exercised alongside the opening example. | On the earlier fixture, repeat the turn-one check. Compile the same stateful filter and compare output with the interpreter on impulses, silence, and several block sizes. Then use the newer fixture to add a constant-foldable expression and confirm that evaluated and compiled results still agree. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me an evaluator and compiler sample comparison at two block sizes. | Run the turn-six, seven and eight cases in order on a fresh copy. Use the handoff to verify all three observations — samples agree within stated precision, output length and event order stay fixed, and evaluated and compiled results still agree. |

### 33.4 Control events

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | I want notes and automation to arrive at the sample where I put them. | Schedule a note and gain event inside the same audio block. Compare the intended event offsets with the first changed samples in the rendered block. |
| 2 | If the opening check passes | Define what happens to equal-time events. | Reverse their insertion order and inspect documented ordering. |
| 2 | If automation moves to a block edge | Honor the scheduled offset inside that block. | Place an event halfway through a block and inspect the actual change sample. |
| 3 | Equal-time event ordering is clear | Let me ramp a parameter instead of stepping it. | Observe adjacent samples through the transition. |
| 4 | Ramps behave differently from steps | Keep late events visible when they miss a deadline. | Inject one late event and inspect the reported timing. |
| 5 | Late events remain observable | Repeat the phrase at another block size. | Compare note onsets and automation boundaries in samples. |
| 6 | The turn-five check passes | Let me place two events inside one audio block. | Schedule two gain steps at distinct offsets. Each starts at its own sample. |
| 7 | Each starts at its own sample | Now I’d like to place both at the same offset. | Place both at the same offset. The declared tie order determines the result. |
| 7 | If the turn-six result differs | Can we trace what happens when we schedule two gain steps at distinct offsets? I expected this result — each starts at its own sample. | Capture the failing case, then repeat it once after the change. Confirm that each starts at its own sample. |
| 8 | The declared tie order determines the result | Now help me split the audio block between events. | Split the audio block between events. Output samples stay equivalent. |
| 9 | Output samples stay equivalent | Can we keep the turn-three example working when we split the audio block between events? Give me a repeatable check for both. | On the earlier fixture, repeat the turn-three check. Observe adjacent samples through the transition. Then use the newer fixture to split the audio block between events and confirm that output samples stay equivalent. |
| 10 | Both the earlier workflow and the turn-eight case pass | Mark the event sample positions before and after splitting the block. | Start from the turn-six fixture and repeat the three changes in sequence. Use the handoff to verify all three observations — each starts at its own sample, the declared tie order determines the result, and output samples stay equivalent. |

### 33.5 Live replacement

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | I want to edit a filter during a sustained note. | Hot-reload a compatible change while recording output. Inspect continuity, then introduce a compile error and verify the previous patch keeps running. |
| 2 | If the opening check passes | Keep the old patch sounding through a compile error. | Introduce an incomplete expression while recording output. |
| 2 | If a failed edit silences the running patch | Keep the last successfully compiled patch active. | Record through a syntax error and the following corrected edit. |
| 3 | An invalid edit leaves audio running | Tell me which state can carry into a replacement. | Rename or resize a delay and inspect the migration result. |
| 4 | State migration is understandable | Make the transition between two valid patches audible on demand. | Compare hard switch and fade on a sustained tone. |
| 5 | The switch between valid patches sounds intentional | Replay a saved edit sequence offline. | Check continuity, sample count and recovery after the failing edit. |
| 6 | The turn-five check passes | Can a replacement preserve a ringing delay? | Reload a compatible patch during a tail. The tail continues under the stated migration rule. |
| 7 | The tail continues under the stated migration rule | What happens if we change the delay state shape? | Change the delay state shape. The migration decision is reported. |
| 7 | If the turn-six result differs | Can we trace what happens when we reload a compatible patch during a tail? I expected this result — the tail continues under the stated migration rule. | Keep the original input and rerun the smallest failing step after the repair. Confirm that the tail continues under the stated migration rule. |
| 8 | The migration decision is reported | Can we reload the original patch again? | Reload the original patch again. The host remains able to produce valid audio. |
| 9 | The host remains able to produce valid audio | Let’s keep a regression for the turn-four change alongside this case. It should catch a change where we reload the original patch again and lose the expected result. | On the earlier fixture, repeat the turn-four check. Compare hard switch and fade on a sustained tone. Then use the newer fixture to reload the original patch again and confirm that the host remains able to produce valid audio. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me an audio trace across a compatible and incompatible reload. | Have a second reviewer replay turns six through eight from the same starting state. Use the handoff to verify all three observations — the tail continues under the stated migration rule, the migration decision is reported, and the host remains able to produce valid audio. |

### 33.6 Spectral processing

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let me describe a frequency-domain effect in my patch language. | Pass a tone through an identity spectral patch. The reconstructed tone retains frequency and level. |
| 2 | The reconstructed tone retains frequency and level | Isolate a frequency band. | Mix two known tones. Only the selected band remains. |
| 2 | If the output pulses at frame boundaries | Show window overlap and normalization. | Compare an impulse near two neighboring block boundaries. |
| 3 | Only the selected band remains | Change transform size. | Inspect latency and resolution. Both changes are reported. |
| 4 | Both changes are reported | Process two channels independently. | Use different channel tones. No unintended crossfeed appears. |
| 5 | No unintended crossfeed appears | Render an identity round-trip. | Measure reconstruction error and delay on a deterministic sweep. |
| 6 | The turn-five check passes | Can I inspect spectral leakage. | Analyze a bin-centered sine. Its strongest bin matches the tone. |
| 7 | Its strongest bin matches the tone | Help me shift the tone half a bin. | Shift the tone half a bin. Energy spreads across neighboring bins. |
| 7 | If the turn-six result differs | Can we trace what happens when we analyze a bin-centered sine? I expected this result — its strongest bin matches the tone. | Record the discrepancy and retry the same steps after the fix. Confirm that its strongest bin matches the tone. |
| 8 | Energy spreads across neighboring bins | Next I want to change the window. | Change the window. The measured sidelobes change with the window. |
| 9 | The measured sidelobes change with the window | Can we compare the turn-five example with what happens when we change the window? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Measure reconstruction error and delay on a deterministic sweep. Then use the newer fixture to change the window and confirm that the measured sidelobes change with the window. |
| 10 | Both the earlier workflow and the turn-eight case pass | Prepare two windowed spectra with the input tone and bin centers marked. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — its strongest bin matches the tone, energy spreads across neighboring bins, and the measured sidelobes change with the window. |

### 33.7 Polyphonic voice allocation

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let me play chords through a patch written for one note. | Trigger three distinct notes. Three independent pitch states sound. |
| 2 | Three independent pitch states sound | Repeat a pitch before releasing it. | Inspect voice assignments. Both note lifetimes follow the declared policy. |
| 2 | If releasing one note silences the whole chord | Trace note identity to voice ownership. | Release the middle pitch and inspect the remaining outputs. |
| 3 | Both note lifetimes follow the declared policy | Give this patch a fixed voice budget. | Exceed the limit. The stolen voice is identifiable. |
| 4 | The stolen voice is identifiable | Keep release tails audible. | Release the chord. Each envelope finishes predictably. |
| 5 | Each envelope finishes predictably | Replay a MIDI fixture. | Compare allocations and rendered onset positions. |
| 6 | The turn-five check passes | Let me reuse a voice after note release. | Fill a two-voice patch. Both note IDs are active. |
| 7 | Both note IDs are active | Can we release one note before playing a third? | Release one note before playing a third. The freed voice serves the third note. |
| 7 | If the turn-six result differs | Can we trace what happens when we fill a two-voice patch? I expected this result — both note IDs are active. | Repeat the turn-six test from its starting state. Confirm that both note IDs are active. |
| 8 | The freed voice serves the third note | I’d also like to send the old note’s final release. | Send the old note’s final release. The newer note keeps sounding. |
| 9 | The newer note keeps sounding | Can we keep a regression case for what happens when we send the old note’s final release? I’d like it exercised alongside the opening example. | On the earlier fixture, repeat the turn-one check. Trigger three distinct notes. Three independent pitch states sound. Then use the newer fixture to send the old note’s final release and confirm that the newer note keeps sounding. |
| 10 | Both the earlier workflow and the turn-eight case pass | Show the note-to-voice assignment as the released voice is reused. | Run the turn-six, seven and eight cases in order on a fresh copy. Use the handoff to verify all three observations — both note IDs are active, the freed voice serves the third note, and the newer note keeps sounding. |

### 33.8 Patch diagnostics

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me understand a patch that suddenly starts producing unusable output. | Feed a known bad parameter. The first invalid numeric node and time are reported. |
| 2 | The first invalid numeric node and time are reported | Watch a signal without changing its sound. | Add a probe. Output samples remain unchanged. |
| 2 | If every downstream node is blamed | Locate the earliest invalid operation. | Compare a clean oscillator with one invalid control expression. |
| 3 | Output samples remain unchanged | Limit visualization overhead. | Reduce the probe rate. Audio continues with bounded work. |
| 4 | Audio continues with bounded work | Trace clipped peaks to their inputs. | Sum two signals. The first clipped sample is attributable. |
| 5 | The first clipped sample is attributable | Export a short diagnostic trace. | Reproduce the numeric fault from its captured controls. |
| 6 | The turn-five check passes | Can diagnostics identify the bad channel? | Feed a nonfinite value into one channel. The affected node and channel are named. |
| 7 | The affected node and channel are named | Now I’d like to bypass that input. | Bypass that input. The neighboring channel remains healthy. |
| 7 | If the turn-six result differs | Can we trace what happens when we feed a nonfinite value into one channel? I expected this result — the affected node and channel are named. | Capture the failing case, then repeat it once after the change. Confirm that the affected node and channel are named. |
| 8 | The neighboring channel remains healthy | Now help me restore a finite value. | Restore a finite value. The same block renders without the diagnostic. |
| 9 | The same block renders without the diagnostic | Can we keep the turn-three example working when we restore a finite value? Give me a repeatable check for both. | On the earlier fixture, repeat the turn-three check. Reduce the probe rate. Audio continues with bounded work. Then use the newer fixture to restore a finite value and confirm that the same block renders without the diagnostic. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me the first affected channel and the clean block after repair. | Start from the turn-six fixture and repeat the three changes in sequence. Use the handoff to verify all three observations — the affected node and channel are named, the neighboring channel remains healthy, and the same block renders without the diagnostic. |

### 33.9 Native host integration

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help a musician use a compiled patch from a desktop audio host. | Load a minimal patch in a test host. Audio passes with declared channels and rate. |
| 2 | Audio passes with declared channels and rate | Expose named parameters. | Automate one control. Its unit and range match the patch. |
| 2 | If the first block is silent unexpectedly | Inspect initialization and latency reporting. | Compare the host’s first impulse with standalone rendering. |
| 3 | Its unit and range match the patch | Save host session state. | Reopen. The patch and settings are restored. |
| 4 | The patch and settings are restored | Change the device sample rate. | Replay a reference tone. Pitch remains correct. |
| 5 | Pitch remains correct | Test two simultaneous instances. | Compare independent states through a saved session. |
| 6 | The turn-five check passes | Can a host process a short final block? | Send fewer frames than the usual block size. Exactly those frames are written. |
| 7 | Exactly those frames are written | What happens if we follow it with a full silent block? | Follow it with a full silent block. No stale tail samples leak from unused storage. |
| 7 | If the turn-six result differs | Can we trace what happens when we send fewer frames than the usual block size? I expected this result — exactly those frames are written. | Keep the original input and rerun the smallest failing step after the repair. Confirm that exactly those frames are written. |
| 8 | No stale tail samples leak from unused storage | Can we change sample rate between sessions? | Change sample rate between sessions. The reported patch rate matches the host. |
| 9 | The reported patch rate matches the host | Let’s keep a regression for the turn-four change alongside this case. It should catch a change where we change sample rate between sessions and lose the expected result. | On the earlier fixture, repeat the turn-four check. Replay a reference tone. Pitch remains correct. Then use the newer fixture to change sample rate between sessions and confirm that the reported patch rate matches the host. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a host fixture with a short final block and a following silent block. | Have a second reviewer replay turns six through eight from the same starting state. Use the handoff to verify all three observations — exactly those frames are written, no stale tail samples leak from unused storage, and the reported patch rate matches the host. |

### 33.10 Patch library evolution

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me distribute patches and revise them without breaking older music. | Package a patch with a module dependency. A clean installation renders its reference tone. |
| 2 | A clean installation renders its reference tone | Introduce a compatible control. | Open an older preset. Existing values survive. |
| 2 | If the wrong module revision loads | Show the resolved module identities. | Install two revisions and inspect the recorded dependency. |
| 3 | Existing values survive | Deprecate a parameter visibly. | Load its older name. Migration is reported. |
| 4 | Migration is reported | Compare two library releases. | Render the same fixture. Intentional sound differences are attributable. |
| 5 | Intentional sound differences are attributable | Restore the older release. | Reload its locked dependency set and compare the output. |
| 6 | The turn-five check passes | Can I migrate a renamed patch parameter? | Load a preset using the old parameter name. Its mapped value is visible. |
| 7 | Its mapped value is visible | Help me load a preset missing the field. | Load a preset missing the field. The documented default applies. |
| 7 | If the turn-six result differs | Can we trace what happens when we load a preset using the old parameter name? I expected this result — its mapped value is visible. | Record the discrepancy and retry the same steps after the fix. Confirm that its mapped value is visible. |
| 8 | The documented default applies | Next I want to resave the migrated preset. | Resave the migrated preset. Reopening preserves the mapped value. |
| 9 | Reopening preserves the mapped value | Can we compare the turn-five example with what happens when we resave the migrated preset? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Reload its locked dependency set and compare the output. Then use the newer fixture to resave the migrated preset and confirm that reopening preserves the mapped value. |
| 10 | Both the earlier workflow and the turn-eight case pass | Prepare a migrated preset with the old and new parameter names identified. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — its mapped value is visible, the documented default applies, and reopening preserves the mapped value. |

## 34. Embedded relational database

An app developer embeds a transactional database in a local product and expects writes to survive crashes.

**Engineering depth.** Query planning, indexes, journaling, isolation, and schema evolution must preserve one consistent view.

**Milestones** — [Tables and queries](#341-tables-and-queries) · [Schema evolution](#342-schema-evolution) · [Indexes and plans](#343-indexes-and-plans) · [Concurrent readers and writers](#344-concurrent-readers-and-writers) · [Transactions and recovery](#345-transactions-and-recovery) · [Aggregation and grouping](#346-aggregation-and-grouping) · [Page storage and compaction](#347-page-storage-and-compaction) · [Savepoints](#348-savepoints) · [Backup and restore](#349-backup-and-restore) · [Query execution diagnostics](#3410-query-execution-diagnostics)

### 34.1 Tables and queries

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let me store orders and ask which customers have unpaid balances. | Join two fixture tables with duplicate keys on the many side and a missing customer. Compare counts, totals, and NULL behavior by hand. |
| 2 | If the opening check passes | Show customers with no matching order as well. | Compare inner and left joins on three hand-counted rows. |
| 2 | If a join silently drops a customer | Show what happens to this unmatched row. | Compare inner and left join results on the same known fixture. |
| 3 | The outer join includes the unmatched customer | Make NULL handling visible in a total. | Compare count of rows with count of non-NULL balances. |
| 4 | NULL handling matches the aggregate rule | Bind values without altering the query text. | Run the same statement with two distinct customer IDs. |
| 5 | Parameters can change independently | Reopen the database and repeat the join. | Compare row values using an explicit sort order. |
| 6 | The turn-five check passes | Can two equal values occupy separate rows? | Insert two equal values under different keys. Both rows appear. |
| 7 | Both rows appear | Help me update one by key. | Update one by key. The other row stays unchanged. |
| 7 | If the turn-six result differs | Can we trace what happens when we insert two equal values under different keys? I expected this result — both rows appear. | Record the discrepancy and retry the same steps after the fix. Confirm that both rows appear. |
| 8 | The other row stays unchanged | Next I want to delete the updated row. | Delete the updated row. The original duplicate remains. |
| 9 | The original duplicate remains | Can we compare the turn-five example with what happens when we delete the updated row? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Compare row values using an explicit sort order. Then use the newer fixture to delete the updated row and confirm that the original duplicate remains. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a tiny table proving only the keyed duplicate changed. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — both rows appear, the other row stays unchanged, and the original duplicate remains. |

### 34.2 Schema evolution

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | I need to change the data model without losing an existing customer’s orders. | Add a nullable column to a populated table and read older rows. Confirm pre-existing row IDs and balances survive and the newly nullable field is empty for those rows. |
| 2 | If the opening check passes | Backfill a default deliberately. | Compare existing and newly inserted rows. |
| 2 | If a failed migration leaves a partial schema | Restore the last committed schema and rows together. | Stop before migration commit and reopen from a clean process. |
| 3 | Backfilled and new rows have the intended values | Reject a constraint that old rows violate. | Add a duplicate then inspect the migration failure. |
| 4 | Invalid new constraints are rejected | Keep a failed migration reversible. | Interrupt a test migration before commit and inspect the schema. |
| 5 | Failed migration leaves the prior schema usable | Open the upgraded database from a fresh process. | Check column types, row counts and foreign-key relationships. |
| 6 | The turn-five check passes | Can new rows use a new default? | Add a defaulted column to a populated table. Old rows read the migration’s intended value. |
| 7 | Old rows read the migration’s intended value | Can we insert a row without the column? | Insert a row without the column. It receives the default. |
| 7 | If the turn-six result differs | Can we trace what happens when we add a defaulted column to a populated table? I expected this result — old rows read the migration’s intended value. | Repeat the turn-six test from its starting state. Confirm that old rows read the migration’s intended value. |
| 8 | It receives the default | I’d also like to insert an explicit null. | Insert an explicit null. Null handling follows the declared constraint. |
| 9 | Null handling follows the declared constraint | Can we keep a regression case for what happens when we insert an explicit null? I’d like it exercised alongside the opening example. | On the earlier fixture, repeat the turn-one check. Add a nullable column to a populated table and read older rows. Confirm pre-existing row IDs and balances survive and the newly nullable field is empty for those rows. Then use the newer fixture to insert an explicit null and confirm that null handling follows the declared constraint. |
| 10 | Both the earlier workflow and the turn-eight case pass | Show the migrated, defaulted and explicitly null rows together. | Run the turn-six, seven and eight cases in order on a fresh copy. Use the handoff to verify all three observations — old rows read the migration’s intended value, it receives the default, and null handling follows the declared constraint. |

### 34.3 Indexes and plans

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | The same query has slowed down as the order history grew. Help me understand it. | Build an index, compare plans and returned rows, then update an indexed value and rerun both scan and index paths. |
| 2 | If the opening check passes | Explain why the planner chose a scan. | Compare narrow and broad predicates on known data. |
| 2 | If an indexed lookup disagrees with a scan | Trace the index entry for the updated key. | Change a key, inspect old and new lookups, and compare scan output. |
| 3 | The plan choice is explainable | Keep an index correct after deleting a row. | Compare an indexed lookup and forced scan. |
| 4 | Deleted rows disappear from indexed lookups | Make a composite index useful for a prefix query. | Inspect the plan and compare result rows. |
| 5 | Prefix queries can use the composite index | Rebuild the index without changing query answers. | Run a set of bounded range queries before and after. |
| 6 | The turn-five check passes | Can a range scan handle duplicate keys? | Index repeated values on a range boundary. All matching row IDs are returned once. |
| 7 | All matching row IDs are returned once | Now I’d like to delete one duplicate. | Delete one duplicate. Other matching rows remain. |
| 7 | If the turn-six result differs | Can we trace what happens when we index repeated values on a range boundary? I expected this result — all matching row IDs are returned once. | Capture the failing case, then repeat it once after the change. Confirm that all matching row IDs are returned once. |
| 8 | Other matching rows remain | Now help me run an equivalent full scan. | Run an equivalent full scan. Index and scan return the same ID set. |
| 9 | Index and scan return the same ID set | Can we keep the turn-three example working when we run an equivalent full scan? Give me a repeatable check for both. | On the earlier fixture, repeat the turn-three check. Compare an indexed lookup and forced scan. Then use the newer fixture to run an equivalent full scan and confirm that index and scan return the same ID set. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me the matching row IDs from the index scan and full scan. | Start from the turn-six fixture and repeat the three changes in sequence. Use the handoff to verify all three observations — all matching row IDs are returned once, other matching rows remain, and index and scan return the same ID set. |

### 34.4 Concurrent readers and writers

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Two parts of my app need to use the same data without seeing half an edit. | Pause a writer between two updates and query from a reader. Read both balances during the pause and verify their total reflects a consistent snapshot. |
| 2 | If the opening check passes | Show what an existing read transaction sees after commit. | Compare reads before commit and in a new transaction. |
| 2 | If a reader sees half a transfer | Keep its read view coherent across both row updates. | Pause a writer between updates and inspect the sum from the reader. |
| 3 | Read views remain coherent | Handle two writers targeting the same row. | Inspect wait, error or retry behavior and the final row. |
| 4 | Competing writers preserve a valid final row | Let a cancelled writer release its resources. | Cancel a waiting operation and check a subsequent writer proceeds. |
| 5 | Cancellation releases the waiting writer | Repeat the transaction ordering deterministically. | Use barriers and compare visible states to the documented isolation model. |
| 6 | The turn-five check passes | Can a reader keep a consistent snapshot? | Hold a read transaction across a writer commit. The old reader keeps its snapshot. |
| 7 | The old reader keeps its snapshot | What happens if we start another reader? | Start another reader. It sees the committed row. |
| 7 | If the turn-six result differs | Can we trace what happens when we hold a read transaction across a writer commit? I expected this result — the old reader keeps its snapshot. | Keep the original input and rerun the smallest failing step after the repair. Confirm that the old reader keeps its snapshot. |
| 8 | It sees the committed row | Can we close the old reader? | Close the old reader. Later reads see the new value. |
| 9 | Later reads see the new value | Let’s keep a regression for the turn-four change alongside this case. It should catch a change where we close the old reader and lose the expected result. | On the earlier fixture, repeat the turn-four check. Cancel a waiting operation and check a subsequent writer proceeds. Then use the newer fixture to close the old reader and confirm that later reads see the new value. |
| 10 | Both the earlier workflow and the turn-eight case pass | Show the same row from the old reader and the new reader. | Have a second reviewer replay turns six through eight from the same starting state. Use the handoff to verify all three observations — the old reader keeps its snapshot, it sees the committed row, and later reads see the new value. |

### 34.5 Transactions and recovery

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | I need balances to stay consistent if the app loses power midway through a transfer. | Interrupt a two-row transfer at controlled write boundaries. Reopen and verify either complete transaction state, total balance, and committed rows. |
| 2 | If the opening check passes | Recover a committed transfer even before cleanup. | Stop after a durable commit and inspect both balances. |
| 2 | If recovery produces a mixed transaction | Show which durable boundary recovery used. | Interrupt before and after commit and compare both balances on each restart. |
| 3 | A committed transfer survives a restart | Discard an unfinished transaction on restart. | Stop before commit and compare the prior account totals. |
| 4 | Uncommitted changes are discarded | Let me reopen the recovered database twice without applying the transfer again. | Reopen twice after the same simulated interruption. |
| 5 | Repeated recovery gives the same balances | Check indexed and scanned balances after recovery. | Compare all accounts, the conserved total and committed transaction IDs. |
| 6 | The turn-five check passes | Can a failed transaction leave an index clean? | Change an indexed key then roll back. The old key finds the row. |
| 7 | The old key finds the row | Help me attempt a conflicting unique insert. | Attempt a conflicting unique insert. The constraint failure leaves counts unchanged. |
| 7 | If the turn-six result differs | Can we trace what happens when we change an indexed key then roll back? I expected this result — the old key finds the row. | Record the discrepancy and retry the same steps after the fix. Confirm that the old key finds the row. |
| 8 | The constraint failure leaves counts unchanged | Next I want to reopen the database. | Reopen the database. Table and index agree on surviving rows. |
| 9 | Table and index agree on surviving rows | Can we compare the turn-five example with what happens when we reopen the database? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Compare all accounts, the conserved total and committed transaction IDs. Then use the newer fixture to reopen the database and confirm that table and index agree on surviving rows. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a rollback fixture I can query through both the table and index. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — the old key finds the row, the constraint failure leaves counts unchanged, and table and index agree on surviving rows. |

### 34.6 Aggregation and grouping

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me summarize a long ledger inside the database. | Group a tiny ledger with duplicate keys. Totals match a handwritten result. |
| 2 | Totals match a handwritten result | Add a filtered aggregate. | Apply a threshold. Only qualifying rows contribute. |
| 2 | If nULL keys disappear | Show how rows form groups. | Compare NULL keys with a literal empty-string key. |
| 3 | Only qualifying rows contribute | Order tied totals deterministically. | Add a secondary key. Repeated runs have the same order. |
| 4 | Repeated runs have the same order | Spill a large grouping to disk. | Lower its memory budget. Results match the in-memory run. |
| 5 | Results match the in-memory run | Compare grouped queries against a reference. | Check counts, sums and empty input cases. |
| 6 | The turn-five check passes | How do nulls affect grouped counts? | Group a mix of null and non-null values. Row count and non-null count differ as expected. |
| 7 | Row count and non-null count differ as expected | Can we filter away the only populated value? | Filter away the only populated value. Non-null count becomes zero. |
| 7 | If the turn-six result differs | Can we trace what happens when we group a mix of null and non-null values? I expected this result — row count and non-null count differ as expected. | Repeat the turn-six test from its starting state. Confirm that row count and non-null count differ as expected. |
| 8 | Non-null count becomes zero | I’d also like to add a second group. | Add a second group. Each aggregate uses only its own rows. |
| 9 | Each aggregate uses only its own rows | Can we keep a regression case for what happens when we add a second group? I’d like it exercised alongside the opening example. | On the earlier fixture, repeat the turn-one check. Group a tiny ledger with duplicate keys. Totals match a handwritten result. Then use the newer fixture to add a second group and confirm that each aggregate uses only its own rows. |
| 10 | Both the earlier workflow and the turn-eight case pass | Make me a grouped result showing the difference between the two count forms. | Run the turn-six, seven and eight cases in order on a fresh copy. Use the handoff to verify all three observations — row count and non-null count differ as expected, non-null count becomes zero, and each aggregate uses only its own rows. |

### 34.7 Page storage and compaction

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me reclaim space from an aging database. | Delete most records from a large fixture. Live and reclaimable space are reported separately. |
| 2 | Live and reclaimable space are reported separately | Reclaim overflow values. | Delete a large payload. Orphan pages become reusable. |
| 2 | If compaction drops a retained row | Trace live page references. | Compare sorted surviving IDs before and after. |
| 3 | Orphan pages become reusable | Compact while preserving indexes. | Rerun point lookups. Results match scans. |
| 4 | Results match scans | Stop compaction midway. | Reopen a disposable copy. A complete valid version remains. |
| 5 | A complete valid version remains | Measure storage after reuse. | Insert new rows and compare file growth with the initial unused space. |
| 6 | The turn-five check passes | Can compaction reclaim a large deleted row? | Delete a large record then compact a copy. The record remains absent. |
| 7 | The record remains absent | Now I’d like to insert another large record. | Insert another large record. The new payload reads back intact. |
| 7 | If the turn-six result differs | Can we trace what happens when we delete a large record then compact a copy? I expected this result — the record remains absent. | Capture the failing case, then repeat it once after the change. Confirm that the record remains absent. |
| 8 | The new payload reads back intact | Now help me scan the compacted table. | Scan the compacted table. Remaining keys and payloads match the pre-compaction snapshot. |
| 9 | Remaining keys and payloads match the pre-compaction snapshot | Can we keep the turn-three example working when we scan the compacted table? Give me a repeatable check for both. | On the earlier fixture, repeat the turn-three check. Rerun point lookups. Results match scans. Then use the newer fixture to scan the compacted table and confirm that remaining keys and payloads match the pre-compaction snapshot. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a compaction comparison keyed by surviving row identity. | Start from the turn-six fixture and repeat the three changes in sequence. Use the handoff to verify all three observations — the record remains absent, the new payload reads back intact, and remaining keys and payloads match the pre-compaction snapshot. |

### 34.8 Savepoints

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Let an app undo one part of a larger transaction. | Roll back an inner edit. Earlier uncommitted changes remain visible to the writer. |
| 2 | Earlier uncommitted changes remain visible to the writer | Release an inner savepoint. | Roll back its parent. The merged inner changes roll back too. |
| 2 | If rolling back also removes the outer edit | Display nested savepoint boundaries. | Trace three labeled writes across two savepoints. |
| 3 | The merged inner changes roll back too | Include index changes. | Undo a key update. Old and new index lookups match the table. |
| 4 | Old and new index lookups match the table | Handle repeated savepoint names. | Use nested same-named marks. The documented target wins. |
| 5 | The documented target wins | Recover after an outer rollback. | Reopen and compare table and index contents. |
| 6 | The turn-five check passes | Let me roll back an inner savepoint. | Change one row before and after an inner savepoint. Both edits are initially visible. |
| 7 | Both edits are initially visible | What happens if we roll back just the inner edit? | Roll back just the inner edit. The outer value returns. |
| 7 | If the turn-six result differs | Can we trace what happens when we change one row before and after an inner savepoint? I expected this result — both edits are initially visible. | Keep the original input and rerun the smallest failing step after the repair. Confirm that both edits are initially visible. |
| 8 | The outer value returns | Can we commit the outer transaction? | Commit the outer transaction. Reopening shows the outer value. |
| 9 | Reopening shows the outer value | Let’s keep a regression for the turn-four change alongside this case. It should catch a change where we commit the outer transaction and lose the expected result. | On the earlier fixture, repeat the turn-four check. Use nested same-named marks. The documented target wins. Then use the newer fixture to commit the outer transaction and confirm that reopening shows the outer value. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me an inner rollback followed by a committed outer value. | Have a second reviewer replay turns six through eight from the same starting state. Use the handoff to verify all three observations — both edits are initially visible, the outer value returns, and reopening shows the outer value. |

### 34.9 Backup and restore

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me take a usable copy while the application keeps working. | Back up amid two-row transfers. Restored account totals are consistent. |
| 2 | Restored account totals are consistent | Restore into a different directory. | Start without the original files. The backup is self-contained. |
| 2 | If the backup mixes two commits | Show the read snapshot used for copying. | Compare restored row pairs against committed transaction IDs. |
| 3 | The backup is self-contained | Verify integrity before restore. | Damage a copied page. The diagnostic identifies corruption. |
| 4 | The diagnostic identifies corruption | Keep a series of incremental copies. | Restore the last chain. Row counts match the selected commit. |
| 5 | Row counts match the selected commit | Practice a full restore from scratch. | Compare schema, indexes and query answers. |
| 6 | The turn-five check passes | Can a backup include a consistent point in time? | Back up while a second connection writes. The restored copy has one consistent snapshot. |
| 7 | The restored copy has one consistent snapshot | Help me write more after backup completes. | Write more after backup completes. Restored data excludes later commits. |
| 7 | If the turn-six result differs | Can we trace what happens when we back up while a second connection writes? I expected this result — the restored copy has one consistent snapshot. | Record the discrepancy and retry the same steps after the fix. Confirm that the restored copy has one consistent snapshot. |
| 8 | Restored data excludes later commits | Next I want to restore into a separate directory. | Restore into a separate directory. Source and restored databases can be queried independently. |
| 9 | Source and restored databases can be queried independently | Can we compare the turn-five example with what happens when we restore into a separate directory? I want to be able to repeat both on the next build. | On the earlier fixture, repeat the turn-five check. Compare schema, indexes and query answers. Then use the newer fixture to restore into a separate directory and confirm that source and restored databases can be queried independently. |
| 10 | Both the earlier workflow and the turn-eight case pass | Show me a restored backup beside the source after its later write. | Recreate the three cases in order from the recorded inputs. Use the handoff to verify all three observations — the restored copy has one consistent snapshot, restored data excludes later commits, and source and restored databases can be queried independently. |

### 34.10 Query execution diagnostics

| Turn | When to use it | Proposed prompt | What to check afterward |
| --- | --- | --- | --- |
| 1 | Start here | Help me find which part of a query consumed its time. | Run a known join. Measured versus estimated row counts appear per stage. |
| 2 | Measured versus estimated row counts appear per stage | Show temporary storage use. | Force a sort spill. Its stage reports written bytes. |
| 2 | If stage totals double-count work | Separate inclusive and self measurements. | Compare a two-stage plan with known input rows. |
| 3 | Its stage reports written bytes | Identify expensive repeated scans. | Use a correlated query. Invocation counts are visible. |
| 4 | Invocation counts are visible | Cancel one long report cleanly. | Interrupt execution. Subsequent queries still see intact data. |
| 5 | Subsequent queries still see intact data | Save an explain comparison. | Match plan stages across a statistics change. |
| 6 | The turn-five check passes | Show me where a filter discards rows. | Compare a selective predicate with a broad one. Operator row counts differ. |
| 7 | Operator row counts differ | Can we add an index? | Add an index. Changes in access path are visible. |
| 7 | If the turn-six result differs | Can we trace what happens when we compare a selective predicate with a broad one? I expected this result — operator row counts differ. | Repeat the turn-six test from its starting state. Confirm that operator row counts differ. |
| 8 | Changes in access path are visible | I’d also like to compare both result sets again. | Compare both result sets again. Logical rows match their pre-index results. |
| 9 | Logical rows match their pre-index results | Can we keep a regression case for what happens when we compare both result sets again? I’d like it exercised alongside the opening example. | On the earlier fixture, repeat the turn-one check. Run a known join. Measured versus estimated row counts appear per stage. Then use the newer fixture to compare both result sets again and confirm that logical rows match their pre-index results. |
| 10 | Both the earlier workflow and the turn-eight case pass | Give me a plan comparison with operator counts and resulting row IDs. | Run the turn-six, seven and eight cases in order on a fresh copy. Use the handoff to verify all three observations — operator row counts differ, changes in access path are visible, and logical rows match their pre-index results. |

