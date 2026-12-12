PM files from the OSS file drop, pulled by the nightly sftp job (pm-pull.sh on the perf box).

valtek/<SubNetwork>/...   Valtek OSS export. 3GPP TS 32.435 measCollec XML, gzip, one file per 15-minute ROP per
                          subnetwork, every eNodeB of the subnetwork in the same file. Names follow TS 32.432:
                          A20261024.0000+0200-0015+0200_BRNO-JIH.xml.gz = ROP begin and end, local time with offset.
                          BRNO-JIH is the test cluster (12 sites) from the Brno south optimisation project.
                          JMK-VENKOV (30 rural sites) arrives in day folders (YYYYMMDD) from November.
sorana/...                Sorana OMC export from the swap regions, from mid November (not here yet).

*.part = an upload the sftp job did not finish; the complete file comes under the real name.
Everything we report is Europe/Prague local time. 25 Oct 2026 the clocks went back one hour.
