# The rotation plan — v1 (May 2026)

Inputs, both exported by the platform team and loaded into INV (the latest load of each replaces the previous one):
- `credl consumers --inv INV FILE`, FILE = `cred,service,tier`: service uses credential; tier 1 (customer facing,
  money moves), 2, or 3 (internal). The same service listed twice for one credential counts once, at its lowest
  tier number. Prints `consumers: S services, C credentials, U unknown` (distinct services in the file; distinct
  credentials the inventory knows; distinct ones it does not — those are kept but play no part).
- `credl order --inv INV FILE`, FILE = `first,then`: `first` must be rotated before `then` (because `then`'s new
  value is fetched with `first`, or stored where `first` guards it). Prints `order: N constraints`. Constraints that
  name a credential not in the plan are ignored.

`credl plan --inv INV --csv OUT` plans every credential still open (not recorded as rotated):
- blast = the sum over its distinct services of 3 (tier 1), 2 (tier 2) or 1 (tier 3); 0 when nobody is listed;
- order: repeatedly take, among the credentials whose `first`s are all placed, the one with the largest blast,
  then the earliest first_seen, then the smallest cred;
- wave: 1 for a credential with no `first` in the plan, otherwise 1 + the largest wave of its `first`s (rotations in
  the same wave can run in parallel);
- columns `step,wave,cred,rule,owners,services,blast` (rule and owners as in `credl list`, services sorted and
  `;`-joined, empty when none).

If some credentials can never be placed (the constraints loop), nothing is written and the command fails (exit 2)
with one line on stderr: `refused: cannot order N credentials: ID ID ...` naming every credential left unplaced,
sorted.
