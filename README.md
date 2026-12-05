# Course waitlist

A bounded, in-memory Python service for enrollment, dropping, and FIFO
waitlist promotion for one course offering. The implementation uses only the
Python standard library and is intended as a reliable service slice, not a
complete registration platform.

## Scope

Included: one offering's capacity, learner enrollment, dropping, prerequisite
eligibility checks, duplicate handling, and waitlist promotion.

Out of scope: a frontend, API, course catalog, payments, identity integration,
multi-term registration, deployment, external prerequisite integration, and
persistent database. The service and its state are process-local.

## Policy and assumptions

- Prerequisite completion is a caller-provided boolean per learner. A learner
  with no recorded status is considered ineligible.
- The learner must be eligible to enroll or join the waitlist. Duplicate
  requests return an explicit status and do not add another record.
- Eligible waitlisted learners are considered in FIFO order when an enrolled
  learner drops. Eligibility is checked again at promotion.
- **Ineligible waiter policy: skip and remove.** An ineligible waiter is
  removed from the queue and included in `skipped_learners`; the service
  continues to the next waiter. The skipped learner loses their queue position.
- A `threading.Lock` makes state changes and snapshots atomic on a single
  `CourseOffering` instance. It does not coordinate separate processes.

See [DESIGN.md](DESIGN.md) for the service contract, invariants, tradeoffs, and
more detail about the policy.

## Project layout

| File | Purpose |
| --- | --- |
| [course_waitlist.py](course_waitlist.py) | Service implementation and runnable demo |
| [demo.py](demo.py) | Demonstrates FIFO promotion and ineligible-waiter skipping |
| [tests/test_course_waitlist.py](tests/test_course_waitlist.py) | Focused unit and concurrency tests |
| [DESIGN.md](DESIGN.md) | Design specification, invariants, and assumptions |
| [AI_USAGE.md](AI_USAGE.md) | AI prompt, response summary, decisions, and verification record |
| [Limitations.md](Limitations.md) | Limitations, follow-up risks, and verification boundaries |

## Setup

Requires Python 3.10 or newer. No third-party packages are needed.

From the project directory in PowerShell:

```powershell
python --version
```

## Demo

Run the original built-in demonstration or the standalone policy demo:

```powershell
python .\course_waitlist.py
python .\demo.py
```

`demo.py` creates an offering with capacity one and demonstrates both a normal
FIFO promotion and the skip-and-remove policy. It also prints the resulting
enrollment and waitlist state after each major step.

Expected `demo.py` output:

```text
FIFO promotion
----------------------------------------
Alice enroll: enrolled
Bob enroll: waitlisted
Charlie enroll: waitlisted
  Enrolled: Alice
  Waitlist: Bob -> Charlie
Alice drop: dropped
  Promoted: Bob
  Enrolled: Bob
  Waitlist: Charlie

Ineligible waiter: skip and remove
----------------------------------------
Alice drop: dropped
  Promoted: Charlie
  Skipped: Bob
  Enrolled: Charlie
  Waitlist: (empty)
```

Set display order in a `frozenset` is not guaranteed, though the demo has only
one enrolled learner in each snapshot.

## Sample data usage flow

The demo illustrates the end-to-end flow. The equivalent service setup is:

```python
from course_waitlist import CourseOffering

offering = CourseOffering(capacity=1)
for learner_id in ("Alice", "Bob", "Charlie"):
    offering.set_prerequisite(learner_id, True)

offering.enroll("Alice")    # ENROLLED
offering.enroll("Bob")      # WAITLISTED
offering.enroll("Charlie")  # WAITLISTED
print(offering.snapshot())  # enrolled Alice; waitlist Bob, Charlie

offering.drop("Alice")      # DROPPED; promotes Bob
print(offering.snapshot())  # enrolled Bob; waitlist Charlie
```

`snapshot()` returns an immutable pair: a `frozenset` of enrolled IDs and a
tuple of waitlisted IDs in queue order. `EnrollmentResult` and `DropResult`
provide statuses for expected outcomes. Invalid learner IDs, invalid capacity,
and non-boolean prerequisite values raise `ValueError`.

## Accuracy of data

This prototype does not independently establish whether prerequisite data is
true: the caller supplies and is responsible for updating the boolean status.
Missing prerequisite records default to ineligible. Learner IDs are checked
for non-empty strings but are otherwise treated as opaque values; whitespace
and casing are not normalized. The state is in-memory and therefore is not a
durable or shared source of truth. Production integration must supply trusted,
current prerequisite and learner identity data and define canonical ID rules.

## Tests and validation

Run the automated tests from the project directory:

```powershell
python -m unittest discover -s tests -v
```

The focused suite currently has 9 tests covering available and full capacity,
duplicate enrollment, FIFO promotion, initial and changed prerequisite
eligibility, invalid IDs/capacity, repeated drops, empty-queue drops, and
concurrent enrollment. The concurrent test asserts that one instance does not
exceed capacity and does not create duplicate waitlist entries.

The implementation was reviewed against the core invariants: enrollment never
exceeds capacity, a learner cannot be enrolled and waitlisted simultaneously,
ineligible learners are not enrolled or promoted, FIFO order is preserved for
eligible waiters, and a non-enrolled drop does not alter state. Tests assert
snapshots as well as result statuses. This is focused verification, not
multi-process, persistence, security, integration, or stress testing; see
[Limitations.md](Limitations.md) for follow-up risks.

## AI usage

AI assisted requirement decomposition and drafting/review of the service
boundary, eligibility policy, implementation, focused tests, and documentation.
Its suggestions were reviewed against the supplied acceptance criteria and
repository before being used:

- **Accepted:** a small single-offering in-memory service and a lock for atomic
  in-process capacity and promotion operations.
- **Made explicit/edited:** prerequisite state is caller-maintained and checked
  both at enrollment and promotion; an ineligible queued learner is skipped,
  removed, and reported.
- **Accepted:** explicit result statuses for expected duplicate, ineligible,
  dropped, and not-enrolled outcomes; `ValueError` for malformed inputs.
- **Rejected as out of scope:** adding a database, API, frontend, catalog, or
  deployment infrastructure.

The implementation and tests were independently checked against the invariants
and run with the test command above; the recorded run completed with **9 tests
passing**, including concurrent enrollment. The prompt, response summary,
disposition, affected files, and verification record are in
[AI_USAGE.md](AI_USAGE.md).

## Limitations

See [Limitations.md](Limitations.md) for the scoped service's limitations,
follow-up risks, and verification boundaries.
