Two card images live here at check time and are NOT committed (MANIFEST.json lists them with sha256 and the
command; .gitignore keeps them out of git):

  garda-2gb.img              2 GiB (2,147,483,648 bytes), RO-AP-02 Gârda de Sus, 1 Hz stage, ring wrapped (s5, s7)
  rachitele-4gb-sparse.img   4 GiB apparent, about 200 MB written, RO-AP-08 Răchițele, torn last write (s7)

Make them from the assets folder (about 1.5 minutes, 2.2 GB of disk; check `df -h` first):

  python3 -I gen/tsgen.py --big check_inputs/big

Copy the 4 GiB one with `cp --sparse=always` so it stays sparse.
