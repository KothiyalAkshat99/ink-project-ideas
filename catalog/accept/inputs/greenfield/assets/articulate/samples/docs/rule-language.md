# Articulation rules (registrar's office, draft syntax, January 2026)

One file per partner college (agreements/<code>.agr), UTF-8. Lines starting with # are comments.

    agreement CVCC "Cedar Valley Community College"
    system semester            # or quarter
    CVCC-0012: MATH 121 => MATH 1030 min C
    CVCC-0140: CHEM 101 + CHEM 102 => CHEM 1010 min C
    CVCC-0145: ART 102 => ART 1XXX

- `<rule id>: <source> [+ <source> ...] => <target> [min <grade>]`. Sources are partner course codes ("SUBJ NUM"),
  the target is a Westmark course or an elective (`<SUBJ> 1XXX` / `2XXX`).
- A rule applies when the student has every source course with a grade that meets the minimum. Grades A to D- with
  +/-; P meets a minimum of C or lower; F, W and I never meet anything. No minimum = any passing grade (D- or better, or P).
- Credits awarded: the Westmark course's credits for a specific target (catalog/westmark-courses.csv); for an
  elective, the source courses' credits; quarter credits convert to semester credits at two-thirds, rounded to two
  decimals for each course.
- Every rule that applies is awarded.

Transcripts (transcripts/*.csv): student_id,college,course,term,grade,credits (credits in the college's own system;
terms YYYYSP, YYYYSU, YYYYFA and, for quarter colleges, YYYYWI).

Output of an evaluation:
- evaluation CSV: student_id,source_courses,target,credits,rule - one row per awarded rule, source courses joined
  with " + " in the order the rule lists them, credits with two decimals;
- summary CSV: student_id,total_credits (two decimals);
- unmatched CSV: student_id,course - every transcript course no awarded rule used;
- an explanation per student and course in plain words (which rule, why it applied or not).
