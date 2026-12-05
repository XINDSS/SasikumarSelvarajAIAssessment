# Course waitlist

An in-memory, thread-safe service for enrollment, dropping, and FIFO waitlist
promotion in one course offering. It uses only the Python standard library.

## Requirements

Python 3.10 or newer.

## Run the tests

From this directory:

```powershell
python -m unittest discover -s tests -v
```

## Use the service

```python
from course_waitlist import CourseOffering

offering = CourseOffering(capacity=1)
offering.set_prerequisite("learner-1", True)
offering.set_prerequisite("learner-2", True)

offering.enroll("learner-1")  # enrolled
offering.enroll("learner-2")  # waitlisted
offering.drop("learner-1")    # drops learner-1 and promotes learner-2
```

Invalid IDs and invalid capacity raise `ValueError`. Expected business outcomes
are returned as result statuses. See [DESIGN.md](DESIGN.md) for invariants and
assumptions, and [AI_USAGE.md](AI_USAGE.md) for the AI-use and verification
record.
