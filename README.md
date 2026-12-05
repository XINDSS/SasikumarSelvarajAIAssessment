# SasikumarSelvarajAIAssessment
Course Waitlist
To build the enroll → waitlist → drop → promote workflow

1. Enroll a learner
When a learner requests enrollment:
If seats are available and prerequisite requirements are met → enroll them.
A learner can only be enrolled once.
Duplicate enrollment requests should not create duplicate records.

2. Add to waitlist
When the course is full:
Eligible learners are added to a waitlist.
Waitlist must be FIFO (First In First Out).
A learner can appear only once in the waitlist.

3. Drop a learner
When an enrolled learner drops:
A seat becomes available.
Promote the earliest eligible learner from the waitlist.
