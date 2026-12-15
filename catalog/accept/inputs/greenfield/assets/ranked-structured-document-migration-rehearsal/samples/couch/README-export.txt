How these exports were made (Dalia, 2027-02-04)

curl -s "$COUCH/policies/_all_docs?include_docs=true" | jq -c '.rows[].doc | select(.type=="policy")' > policies-sample.ndjson
(same for type=="customer"), run against the 2027-02-03 restore of the CouchDB 1.6 box, first 4,000 policies by _id
range plus every customer they could point to. Design docs (_design/*) left out.

Known mess from 11 years of the old broker app:
- dates: dd/mm/yyyy, ISO, 12-Mar-14, and epoch milliseconds (the 2016-2018 mobile app; it stored local midnight)
- premium: "£312.45", "312.45", "1,204.50", numbers, and whole pounds typed as "312"
- excess: number, string, "250.00", the odd 250.5
- riders: an array in newer docs, an object keyed r1, r2, ... in older ones
- address: nested object, or flat addr1 / addr_town / postcode on pre-2016 docs
- custRef instead of customer_id on 2013-2015 docs
- the old app half-wrote some drafts (draft: true, no polNo)
Target: claims_platform.policies (Postgres 16, JSONB doc column), schema in target-schema.json.
