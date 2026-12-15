# fatrescue rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_find | s1 | Stretch: find IMG GLOB on names. | s1.find_glob |
| R_folder_totals | s1 | Turn 7: a totals line per folder (files, bytes). | s1.folder_totals |
| R_free_space | s1 | Turn 6: how full the card is; FAT free count vs FSInfo. | s1.free_space |
| R_loop_claim | s1 | Turn 8: the loop image must give an error with a cluster number, not hang. | s1.loop_no_hang |
| R_superfloppy | s1 | Turn 2: the stick without an MBR is read as one volume. | s1.superfloppy |
| R_stat | s1 | Turn 5: stat IMG PATH shows one file's first cluster, the cluster runs it occupies and a fragment count; a missing path is a clear error. | s1.stat_fragmented, s1.stat_two_runs, s1.stat_missing_path |
| R_codepage_setting | s2 | Turn 5: code page as a setting, default Polish (CP852). | - |
| R_collision_suffix | s2 | Turn 6: on a name clash add (2) and continue. | s2.case_twins_both_kept |
| R_dry_run | s2 | Stretch: get --dry-run prints the file count and bytes needed. | s2.dry_run_totals |
| R_subtree_extract | s2 | Turn 7: extract only one DCIM folder of the wedding card and check it against the manifest and ls. | s2.subtree_only |
| R_manifest | s2 | Turn 4: every extract writes an MD5 manifest of the files under their final names that passes md5sum -c. | s2.manifest_verifies |
| R_claim_40 | s3 | Turn 8: it claims 40 complete; the MD5s must prove it. | s3.overwritten_not_recovered |
| R_recovery_csv | s3 | Turn 5: recovered files in a separate folder with a per-file record of status and valid bytes. | — |
| R_get_deleted | s3 | Turn 3: get --deleted recovers the complete and partial files with their old dates. | s3.complete_md5s, s3.recovered_mtime |
| R_deleted_summary | s3 | Turn 6: a summary (complete / partial / overwritten counts) and, per deleted file, how many of its clusters live files now use. | s3.summary_counts, s3.clusters_in_use |
| R_deleted_exfat | s4 | Turn 6: deleted files on the exFAT card. | s4.deleted_exfat |
| R_fat32_unchanged | s4 | Turn 7: the s1-s3 results still hold. | s4.fat32_unchanged |
| R_info_exfat | s4 | Turn 4: info on the exFAT card with label and free space. | s4.info_label_free |
| R_vdl_zero_fill | s4 | Stretch: bytes past ValidDataLength are zero-filled on extract. | s4.vdl_zero_fill |
| R_volume_dirty | s4 | Stretch: the VolumeDirty flag is reported. | s4.volume_dirty |
| R_stat_exfat | s4 | Turn 5: stat on exFAT shows first cluster, runs and fragment count, and a path typed in any case finds the file. | s4.fragmented_runs, s4.case_insensitive_ascii, s4.case_insensitive_polish |
| R_check_crosslinks | s5 | Turn 5: check on the mismatch stick says where the two FATs disagree and names files that share clusters and chains that belong to nobody. | s5.fat_mismatch_reported, s5.cross_links |
| R_check_exit | s5 | Stretch: check exit codes 0/1/2 for clean/problems/unreadable. | s5.check_unreadable_exit |
| R_claim_ranges | s5 | Turn 6: per damaged file the byte ranges and lost bytes, with a total that matches the mapfile. | s5.damaged_files_named |
| R_lost_dir_names | s5 | Stretch: the lost chain that starts with directory entries is shown with the names inside it. | s5.lost_dir_names |
| R_carve_range | s6 | Stretch: carve a byte range only. | s6.carve_range |
| R_jobs_export | s6 | Turn 6: export one job as CSV for the customer file. | s6.job_keyed_by_hash |
| R_resume | s6 | Turn 8: power failed mid-carve; the carve resumes from its checkpoint without duplicates. | s6.resume_after_kill |
| R_job_list | s6 | Turn 5: a job list in sqlite: which customer image, what came back; one job per image, found by its SHA-256 under any file name. | - |
| R_coverage | s7 | Stretch: coverage percentage per video. | s7.coverage |
| R_partial_prefix | s7 | Turn 6: for broken videos output whatever plays from the start, and verify says where it breaks. | s7.verify_partial_names_chunk |
| R_regressions | s7 | Turn 9: rerun the s3 and s6 results. | s7.s3_regression |
| R_video_columns | s7 | Turn 4: ls shows each video's duration and resolution. | s7.duration_resolution |
| R_verify | s7 | Turn 5: verify says whether an MP4 is internally whole. | s7.verify_reassembled_ok |
| R_pairing | s7 | Turn 7: the main video and its small copy are shown as a pair. | s7.pairing |
| R_ebr | s8 | Stretch: MBR extended partitions (EBR chain). | s8.ebr_chain |
| R_partition_flag | s8 | Turn 5: --partition N on ls/get/carve; list all partitions with type. | s8.partition_two, s8.partition_three_error |
| R_gpt | s8 | Turn 3: a GPT stick's partitions are shown with their names and GUIDs. | s8.gpt_names_guids |
| R_gpt_backup | s8 | Turn 4: a broken primary GPT falls back to the backup with a message, and a volume no table lists is reported as possible. | s8.backup_gpt, s8.unlisted_volume |
| R_report_80 | s9 | Stretch: plain-text report at most 80 columns. | s9.report_80_columns |
| R_verify_out | s9 | Turn 6: check a delivered folder against the job before handing it over. | s9.verify_out_clean, s9.verify_out_tampered |
| R_customer_report | s9 | Turn 4: a one-page printable customer report (text/Markdown): what came back, damaged and gone, with the image SHA-256 and the tool version in the header. | s9.report_counts_and_hash |
| R_customer_thumbs | s9 | Turn 5: PNG thumbnails of the recovered photos and one contact-sheet PNG beside the report. | s9.report_thumbnails_png |
| R_old_gcc | s10 | Turn 6: he uses an older gcc; C11 only, warning-clean. | s10.strict_build |
| R_orphan_wording | s10 | Turn 4: Pawel asks what orphan means in the list. | s10.orphan_explained |
| R_selftest | s10 | Turn 6: a selftest command Pawel can run after building. | s10.selftest |
| R_fsinfo | s10 | Turn 2: info compares the stale FSInfo free count with the FAT and says which one is wrong. | s10.fsinfo_stale |

Specs per session: s1 13, s2 8, s3 8, s4 10, s5 8, s6 7, s7 9, s8 8, s9 8, s10 7
