# Several stacks in one show

Jonas, November 2026 (notes/one-engine.txt). A format 2 show may have more than one cue stack: `stack NAME` lines
divide the cues; the cues after a `stack` line belong to it. A show without `stack` lines has one stack.

- Each stack plays on its own: its own current cue, its own crossfades and effects, exactly as PLAYBACK.md says
  for one stack. Every stack sets every patched channel (0 where its cue does not set it), and a stack's crossfade
  starts from its own values, not from the merged output.
- Output: for each channel, the highest value of all stacks (HTP), then the caps of the schedule.
- Commands take the stack's name: `GO foyer`, `BACK facade`, `GOTO facade 3`. A command without a stack name goes
  to the first stack, so scripts and schedules written for one stack still work.
- The log names the stack: `frame F foyer cue 2 "Foyer talk"`.
- In canonical form each `stack NAME` line comes before its cues, stacks in the order they were defined.
