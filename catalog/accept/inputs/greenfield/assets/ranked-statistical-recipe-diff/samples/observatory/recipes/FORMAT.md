# Recipe format (observatory analysis team) -- v3, agreed March 2025

A recipe is a YAML file: `recipe`, `version`, `author`, `changed`, `inputs` (named CSV files relative to the
observatory folder) and `steps`, run top to bottom. Every step has a unique `name` (the stage name used in reviews)
and an `op`. The table flowing through the steps is the `episodes` input.

| op | keys | meaning |
|---|---|---|
| filter | where | keep rows where the condition holds. `COL OP VALUE` with OP one of == != < <= > >= in; `in` takes a list. ADMIMETH, PROCODE3, SEX and RESLADST_ONS are codes (text, '2A' is a valid ADMIMETH); EPIORDER and STARTAGE compare as numbers; a blank never passes a numeric comparison. STARTAGE 7001-7007 (age under one year, HES coding) is age 0. |
| recode | column, to, bands | new column `to` from `column`; `bands: esp2013` = the 19 ESP2013 five-year bands 0-4 ... 85-89, 90+ (labels as in reference/esp2013.csv) |
| impute | column, method | `from_same_patient`: a blank value takes the value of the same PSEUDO_ID's most recent other episode in the whole extract (latest EPISTART, then highest EPIKEY) that has one; rows still blank stay blank. `drop`: rows with a blank value are removed. |
| dedupe | key, order_by, keep | one row per key; rows sorted by order_by (numeric) then EPIKEY; keep: first |
| aggregate | by, count | one row per group; `count` = number of rows; the EPIKEYs of each group are its lineage |
| join | with, on | inner join to another input (columns mapped as given); groups without a partner are dropped |
| standardise | by, standard, rate_per, bands | directly standardised rate per group: sum over `bands` of (count / population) x weight, divided by the sum of the weights of `bands`, x rate_per. Groups' counts in bands not listed do not enter the rate. |
| suppress | column, below | rows whose `column` is below the number are published as suppressed (value and rate blank) |

Ordering rules (from the publication checklist):
1. No `impute` after an `aggregate` (imputation works on episodes, never on counts).
2. `suppress` comes after `standardise` (suppression is a publication step; standardising suppressed counts is wrong).
3. A step may only use columns that exist at that point (inputs' columns, or ones made by an earlier `recode`).
