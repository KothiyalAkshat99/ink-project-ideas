# Faculty review of unmatched courses (from July 2026)

Every unmatched transcript course with no rule at all in its college's agreement (a course with a rule that failed on
grade or term is not a faculty question) goes into a review queue for the department that owns the subject
(docs/subject-routing.csv; subjects not listed go to "Registrar"). One queue line per college and course:
department,college,course,title,students (how many evaluated students hold it).
Department decisions come back as a CSV (decisions/*.csv): decision_id,college,course,decision,effective_term,
decided_by; decision is a Westmark course, an elective (SUBJ 1XXX) or NO CREDIT. An approved equivalency becomes a
rule of that college's agreement with the decision id as its rule id, applying from the effective term; NO CREDIT
takes the course out of the queue for good.
