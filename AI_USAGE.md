# AI prompt and use record

## Engineering activity

AI was used to decompose the supplied requirement and draft the service
boundary, policy, implementation, focused tests, and documentation. No
credentials or private project data were included.

## Prompt used

> Implement the bounded course-registration feature described in the user
> request: one offering, enrollment, dropping, prerequisite checks, and FIFO
> waitlist promotion. First inspect the supplied project; if no starter exists,
> use a minimal in-memory service. Include focused automated tests, state the
> ineligible-waiter policy, and provide design, setup, AI-use, and limitation
> documentation. Keep the scope narrow and independently verify the result.

## Relevant AI response summary and disposition

- **Accepted, with explicit policy:** use a single-offering in-memory model and
  a lock around compound capacity/queue mutations because the workspace
  contains no starter interfaces or persistence pattern.
- **Edited:** define eligibility as caller-maintained boolean state, checked
  both on initial enrollment and again on promotion. A learner who becomes
  ineligible while queued is skipped and removed, and the next eligible learner
  is considered. This avoids silently blocking the queue.
- **Accepted:** use explicit result statuses for expected duplicate, ineligible,
  dropped, and not-enrolled outcomes; use `ValueError` for malformed IDs and
  invalid capacity.
- **Rejected as out of scope:** adding a web/API layer, database, frontend,
  catalog, or deployment setup.

## Files and decisions informed

- [course_waitlist.py](course_waitlist.py): service behavior, locking, and
  result types.
- [tests/test_course_waitlist.py](tests/test_course_waitlist.py): focused
  acceptance coverage, including prerequisite changes for a queued learner.
- [DESIGN.md](DESIGN.md): service contract, invariants, policy, and limitations.
- [README.md](README.md): setup and test command.

## Independent verification

The implementation was reviewed against the capacity, uniqueness, FIFO,
eligibility, and invalid-drop invariants. Automated verification command:

```powershell
python -m unittest discover -s tests -v
```

The test cases assert resulting enrollment and queue snapshots rather than
relying only on return statuses. The executed test command completed
successfully: **9 tests passed** (including a concurrent-enrollment capacity
check).
