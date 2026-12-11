How the traces were taken and what counts (Aditi)

strace 6.8: strace -f -tt -e trace=%file,%process -o <name>.strace ninja   (from the build dir)
Every <name>_build/ folder has what ninja knew: <name>.build.ninja (excerpt), <name>.ninja_commands.txt
(ninja -t commands), <name>.ninja_log and the depfiles gcc wrote (-MD).

A READ is a successful open/openat for reading (not O_WRONLY/O_RDWR+O_CREAT, not O_DIRECTORY) or a successful
execve (the binary is read). Failed opens (ENOENT) are probes, not reads.
A target owns every process ninja spawned for it, and their children. Relative paths resolve against the
process's cwd (inherited from the parent, changed by chdir).
DECLARED for a target: its explicit and implicit inputs in build.ninja plus everything in its depfile.
Not inputs: anything under /bin /usr/bin /lib /lib64 /usr/lib /proc /sys /dev, /etc/ld.so.cache (system),
anything under /opt/vendor-toolchain-12.2 (the pinned toolchain), and files the same target wrote before reading them
(cc1's .s in TMPDIR read back by as).
UNDECLARED = read, real path not declared and not in those classes. Report real paths (resolve symlinks with
the runner's symlink list when there is one).
