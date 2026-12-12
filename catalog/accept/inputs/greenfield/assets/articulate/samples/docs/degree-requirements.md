# Degree requirements (advising, September 2026)

programs/requirements.csv: program,requirement,courses (Westmark courses, space-separated, any one satisfies it).
Students' programs: transcripts/students-programs.csv. For each student, in the order the requirements are listed,
the requirement is satisfied by the first listed course the student received as transfer credit that has not
already satisfied an earlier requirement. Output: student_id,program,requirement,satisfied_by (blank if none).
