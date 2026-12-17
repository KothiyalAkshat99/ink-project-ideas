#!/bin/sh
# the two models Dilini made before: run in samples/ with the reference trainer. usage: sh ../gen/make_old.sh ./sproutnet
set -e
"$1" train nets/wand-pool.net --data wand/train.csv --epochs 14 --lr 0.02 --seed 418 --watch wand/test.csv --keep-best --out old/wand-2026-03.snn
"$1" train nets/wand-pool.net --data wand/train.csv --epochs 40 --lr 0.02 --seed 77 --out old/wand-home.snn
# three finished models for the checks that only read a model
"$1" train nets/birds.net --data calls/train.csv --epochs 25 --seed 11 --out ../check_inputs/models/birds.snn
"$1" train nets/wand-pool.net --data wand/train.csv --epochs 8 --lr 0.02 --seed 5 --out ../check_inputs/models/wand.snn
"$1" train nets/wand-flat.net --data wand/train.csv --epochs 8 --lr 0.02 --seed 5 --out ../check_inputs/models/wand-flat.snn
