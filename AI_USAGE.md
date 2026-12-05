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

## Additional prompts

### Limitations documentation

> Create the Limitations.md based on the supplied objective, acceptance
> criteria, scope boundaries, and deliverables. Keep the summary concise,
> scoped to this in-memory prototype, and aligned with its skip-and-remove
> waitlist policy.

### README documentation

> In README.md, include details about policy, project layout, scope, setup,
> tests, demo file details, expected output, sample data usage flow, accuracy
> of data, correctness and validation, and AI usage for the complete work.

The README was further updated to add the standalone demo command and expected
output after `demo.py` was created.

### Standalone demo

> Create a demo.py for this particular project.

The demo request was applied directly to the existing code and model: the
standalone script demonstrates normal FIFO promotion and the
skip-and-remove policy for an ineligible queued learner.

## Additional response dispositions

- **Accepted, edited:** create [Limitations.md](Limitations.md) as a focused
  standalone reference, then link to it from [README.md](README.md) instead of
  duplicating the limitations section.
- **Accepted, expanded:** organize [README.md](README.md) by scope, policy,
  project layout, setup, demo, sample usage, data accuracy, tests and
  validation, AI usage, and limitations.
- **Accepted, added:** create [demo.py](demo.py) as a runnable demonstration
  that shows result statuses, FIFO promotion, skipped learners, and snapshots.
- **Rejected:** no interactive menu or production features were added to
  `demo.py`; it remains a small direct demonstration of scoped behavior.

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
- [README.md](README.md): setup, usage, project layout, validation, and AI summary.
- [Limitations.md](Limitations.md): scoped limitations and follow-up risks.
- [demo.py](demo.py): runnable FIFO and ineligible-waiter demonstrations.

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

The standalone demo was also executed with:

```powershell
python .\demo.py
```

The demo run confirmed normal FIFO promotion and that an ineligible waiter is
skipped, reported, and removed before the next eligible waiter is promoted.
