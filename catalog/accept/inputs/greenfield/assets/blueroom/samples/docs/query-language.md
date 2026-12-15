# Query (deliberately small)

    filter <type> | where <field> = <value> [and <field> = <value> ...] | [bucket <n>m |] count by <field>[, <field>]

Output CSV: (bucket,) the count-by fields, count. Without bucket: sorted by count descending, then the field values;
with bucket (start of the n-minute bucket as YYYY-MM-DDTHH:MM, UTC): sorted by bucket, then field values.
