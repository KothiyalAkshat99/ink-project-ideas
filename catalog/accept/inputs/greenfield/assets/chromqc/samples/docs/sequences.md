# Batches (how the lab runs a sequence)

Each batch folder holds the injections (<batch>_<nnn>.cdf), sequence.csv (injection,vial,type,sample_id,level,file),
batch.txt (batch, date, instrument, column, analyst, method), standards.csv (level,analyte,conc_ug_ml) and
samples.csv (sample_id,product,tablets,volume_ml). Batches converted from the old system (history/) hold only
blanks and SST injections: they have suitability results and no sample results. Types: BLANK, SST (replicate injections of the L3 standard),
CAL (calibration levels L1-L5), CHECK (L3 check standard after every six samples at most), SAMPLE.
Product label claims are in methods/products.csv. Result per sample and analyte: percent of label claim =
concentration found (ug/mL, from the calibration) * volume_ml / 1000 / tablets / claim (mg) * 100, one decimal.
A check standard passes when the concentration found is within the method's tolerance of nominal; the samples
since the previous check are reported only if the check after them passes, per analyte (otherwise INVALID).
Results file: sample_id,analyte,percent_label_claim,status (PASS / FAIL against the specification, or INVALID).
Check file: check,analyte,deviation_pct,result. Calibration file: analyte,slope,intercept.
