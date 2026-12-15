# ranked-git-history-rehearsal rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_real_author | s1 | Turn 4: the author is the real one from the in-body From: line, with encoded names decoded, not the sender. | s1.authors_decoded |
| R_quick_mode | s2 | Turn 4: a quick mode without a worktree (--no-worktree): each patch checked on its own against the branch tip, nothing written. | s2.quick_mode |
| R_context | s3 | Turn 3: a hunk whose context lines include lines an earlier patch added needs that patch too; list it as a context dependency. | s3.context_listed |
| R_dot | s3 | Turn 4: a Graphviz dot file of the dependencies for xdot, nodes named by patch number, an arrow from a patch to each patch it needs. | s3.graph_line_edges, s3.no_false_edge_6_4, s3.context_edges |
| R_upstream_separate | s4 | Turn 4 (M): read the upstream bundle on its own; never fetch it into her repo (no upstream refs or remotes left behind). | s4.no_upstream_in_repo |
| R_pick_blocked | s5 | Turn 4 (add): a pick that needs a patch with a missing base (patch 12 needs 3) says so and names the upstream commits, instead of rehearsing. | s5.pick12_blocked |
| R_no_base_explain | s6 | Turn 4 (add): for a patch git cannot 3-way (base blob not there), show the hunk that does not match and the lines bsp-5.15 has there with the commits that introduced them. | s6.p11_explained |
| R_stale | s7 | Turn 4 (X): when bsp-5.15 has moved and the file under a saved resolution changed, say the resolution is stale and stop on that patch instead of reusing it. | s7.stale_on_moved_branch |
| R_approved | s7 | Turn 3 (add): she approves the tree of a rehearsal, and every later rehearsal says whether its final tree is the approved one. | s7.matches_approved |
| R_screen | s8 | Turn 4 (add): a terminal summary screen (ratatui) with patch status per branch, plus a plain text dump of the same screen for tickets. | s8.screen_dump, s8.screen_stable |
| R_abort | s9 | Turn 2 (add): abort throws a stopped rehearsal away, whatever state its worktree is in: worktree, state and anything it created are gone; her branch, HEAD and index are as before. | s9.abort_clean, s9.abort_then_fresh |
| R_crash | s9 | Turn 3 (reliability): the machine can die in the middle of a patch and leave it half-applied in the worktree's index; resume still ends where a straight run ends. | s9.resume_after_crash |
| R_removed | s10 | Turn 2 (remove): the old --no-worktree quick mode is gone; using it says so and points to rehearse. | s10.no_worktree_removed |
| R_replay_mismatch | s10 | Turn 4 (X): a replay on a branch that has moved since the package says it does not reproduce the approved tree, and why. | s10.replay_on_moved_branch |
| R_readme | s10 | Turn 7 (wrap): the README tells Omer how to replay a package and Tamar how to make one. | s10.readme |

Specs per session: s1 7, s2 7, s3 6, s4 6, s5 5, s6 4, s7 4, s8 6, s9 5, s10 6
