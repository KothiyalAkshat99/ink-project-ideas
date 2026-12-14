The s8 legacy monorepo mirror lives here at check time and is NOT committed (MANIFEST.json lists its files with
sha256 and the command; .gitignore keeps them out of git):

  ledger-core.git/   bare mirror, one pack: 4,001 commits, about 2.3 million objects, about 0.9 GB

Make it from the assets folder (about 2-4 minutes, 1 GB of disk, about 1.5 GB of RAM; check `df -h` first):

  python3 -I gen/credgen.py --big check_inputs/big
