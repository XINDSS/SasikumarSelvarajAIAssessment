# Design specification

## Service boundary and data/API design

`CourseOffering` is an in-memory service for exactly one offering. It exposes:

- `set_prerequisite(learner_id, satisfied)` to record the learner's current
  prerequisite status.
- `enroll(learner_id)` to enroll, enqueue, or return an explicit ineligible or
  duplicate status.
- `drop(learner_id)` to drop an enrolled learner and promote if possible.
- `snapshot()` to return immutable enrolled and waitlist state for inspection.

The service owns a positive integer capacity, a set of enrolled learner IDs, a
FIFO deque of waitlisted IDs, and a prerequisite-status map. No external
database, API framework, identity provider, or frontend is included.

## Invariants

- Enrollment count never exceeds capacity.
- A learner ID is in at most one of the enrolled set and waitlist.
- Repeated enrollment requests do not create duplicate state.
- Only learners currently marked prerequisite-satisfied can be enrolled or
  added to the waitlist.
- Each valid drop removes exactly one enrolled learner. A drop for a
  non-enrolled learner leaves all state unchanged.
- Promotion fills the open seat directly, so no transient extra capacity is
  exposed.

## Promotion and eligibility policy

Eligible learners join at the back of the FIFO queue. Eligibility is checked
again at promotion. The policy is **skip and remove**: a queued learner who is
ineligible when reached is removed from the queue, reported in
`DropResult.skipped_learners`, and the scan continues to the next learner.
Eligible queued learners retain their order. A learner rejected as ineligible
at initial enrollment is not placed on the queue.

Prerequisite state is a simple boolean snapshot controlled by the caller; this
prototype does not connect to a prerequisite system or define how status is
derived.

## Concurrency and persistence

Every state-changing operation and snapshot uses one `threading.Lock`, making
the capacity check plus enroll/queue mutation, and the drop plus promotion,
atomic relative to other calls on this process-local instance. This protects
in-process concurrent requests only. State is volatile and is not shared across
processes or restarts; a production implementation would need transactional
persistence or an equivalent distributed lock/atomic operation.

## Work breakdown

1. Define the single-offering state, eligibility contract, and result statuses.
2. Implement enrollment, duplicate handling, drops, and FIFO promotion under a
   single lock.
3. Add focused tests for capacity, duplicates, FIFO, eligibility changes, and
   invalid/repeated drops.
4. Document setup, policy assumptions, AI assistance, and verification.

## In-scope limitations and follow-up risks

- The service is in-memory, process-local, and non-durable.
- The caller is trusted to maintain accurate prerequisite status.
- A focused concurrent-enrollment test checks the capacity bound, but no
  contention stress/soak test is included.
- Learner IDs are treated as opaque strings; normalization, authorization, and
  audit history are outside this slice.
