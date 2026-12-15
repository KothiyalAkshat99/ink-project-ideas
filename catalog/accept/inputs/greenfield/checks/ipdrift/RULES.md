# ipdrift rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_outside_plan | s1 | Turn 3: leases that fall in no planned subnet are listed as outside the plan. | s1.outside_plan_leases |
| R_declined | s1 | Turn 5: Kea rows with state 1 (declined) are shown as declined, not as in use. | s1.declined |
| R_octal_names | s2 | Turn 3: dhcpd writes non-ASCII hostnames as octal escapes; show the real name. | s2.octal_hostname |
| R_relative_ptr | s2 | Turn 4: read PTR targets the way BIND does (no trailing dot = origin appended), so the mistake shows. | s2.relative_ptr |
| R_zones | s2 | Turn 4: the zone master files are read the way BIND reads them, and every A, AAAA and PTR record is listed. | s2.zone_includes_and_generate, s2.include_loop |
| R_dns_classes | s3 | Turn 2: the DNS classes of his note (dns-orphan, ptr-mismatch, missing-ptr) are in the drift report. | s3.dns_orphan, s3.ptr_mismatch, s3.missing_ptr |
| R_two_ports | s4 | Turn 4: a MAC learned on two edge ports at once is shown with both ports, not one picked at random. | s4.two_edge_ports |
| R_snmp_silence | s4 | Turn 6: a wrong community gets no answer at all; the poll must give up with a clear error, not hang. | s4.snmp_wrong_community |
| R_neigh_seen | s4 | Turn 3: a neighbour-table entry with a MAC counts as seen in the drift report; FAILED does not, so the not-seen class works. | s4.not_seen_camera, s4.neighbour_conflicts, s4.neighbour_only_device |
| R_snmp_poll | s4 | Turn 5: hq-core1's bridge table is polled live over SNMP v2c, with the interface name per MAC. | s4.snmp_poll |
| R_mapped_v4 | s5 | Turn 3: the Wi-Fi controller writes IPv4 as ::ffff:a.b.c.d; it is the IPv4 address. | s5.mapped_ipv4 |
| R_device_count | s5 | Turn 4: the pilot report counts devices, not addresses (one MAC from DUIDs, Kea hwaddr, EUI-64, neighbour and Wi-Fi rows). | s5.device_count |
| R_whois | s5 | Turn 5: a whois-style lookup for an address gives its device: the MAC and its other addresses. | s5.which_device |
| R_property_test | s5 | Turn 8: a property test that every spelling of an address compares equal. | s5.property_test |
| R_explain | s6 | Turn 2: explain ADDRESS lists every observation of the address with source and time. | s6.explain_sources |
| R_explain_v6 | s6 | Turn 4: explain works with any spelling of an IPv6 address and joins the v6 sources. | s6.explain_ipv6_spelling |
| R_reimport | s7 | Turn 4-6: importing the same nights again must not double anything. | s7.reimport |
| R_changes | s7 | Turn 5: "new since DATE" and "gone since DATE" lists from the history. | s7.new_and_gone |
| R_kea26 | s8 | Turn 4: the Kea 2.6 lease file layout (extra pool_id column, escaped commas in user_context) imports like the old one. | s8.kea26_layout |
| R_circuit_id | s8 | Turn 5: show the relay circuit-id (switch:port) Kea 2.6 keeps in user_context next to the lease. | s8.circuit_id |
| R_switch_dumps | s9 | Turn 2: HQ locations come from the switch team's nightly show mac address-table files, uplinks never an answer. | s9.hq_printer_location, s9.hq_pc_location |
| R_moves | s10 | Turn 2: a device that moved keeps its details on the new row, noted "moved from". | s10.moved_gate |
| R_import_file | s10 | Turn 2: the changed and new rows are written as an import file in phpIPAM's template columns, the same bytes every run. | s10.import_rows, s10.repeatable |

Hunt-only specs (odd inputs a person only finds when poking): s1.cut_lease_file, s2.include_loop.

Specs per session: s1 10, s2 9, s3 8, s4 8, s5 8, s6 6, s7 5, s8 8, s9 4, s10 4 (total 70)
