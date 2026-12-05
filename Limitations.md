# Limitations and follow-up risks

This prototype intentionally implements only enrollment, dropping, and FIFO
waitlist promotion for one course offering. It is not a complete registration
platform.

## Current limitations

- **Volatile, single-process state:** enrollment, waitlist, and prerequisite
  status live in memory and disappear when the process exits. The lock protects
  operations on this instance only; separate processes or service instances do
  not share state or coordinate capacity.
- **Caller-owned eligibility:** prerequisite status is a boolean supplied by
  the caller. The service does not verify its source, freshness, or correctness.
- **Fixed waitlist behavior:** eligible learners are queued FIFO. Eligibility
  is checked again on promotion; an ineligible learner is skipped, removed, and
  reported, and the next eligible learner is considered. This is a fixed
  policy, not a configurable policy engine.
- **Opaque learner IDs:** IDs are validated as non-empty strings but are not
  canonicalized, authenticated, or authorized. Equivalent-looking IDs with
  different whitespace or casing may be treated as different learners.
- **No operational integrations:** there is no audit history, notification
  delivery, API, frontend, course catalog, or persistence layer.
- **Single-offering scale:** state is optimized for one offering and has no
  catalog, pagination, or storage-backed queue for larger workloads.

## Risks to address before production use

- Use durable transactional storage and enforce capacity and promotion
  atomically across all application instances.
- Integrate with a trusted prerequisite source and define how quickly changes
  take effect, including while a learner is waitlisted.
- Define identity, authorization, and learner-ID normalization rules so
  enrollment and drop actions cannot be performed for the wrong learner.
- Add durable audit records and reliable promotion/eligibility notifications
  if users or operators need to act on those events.
- Confirm that removing an ineligible waiter is acceptable to the registration
  business process; the current behavior does not retain their queue position.

## Verification boundaries

The focused unit tests cover capacity, duplicates, FIFO promotion, prerequisite
failure and change, invalid/repeated drops, and concurrent enrollment against
one in-memory instance. They do not verify persistence or crash recovery,
multi-process contention, external integrations, notification delivery,
security controls, or long-running contention. Those require additional
design and tests if the service is extended beyond this bounded exercise.

Run the current tests from the project directory:

```powershell
python -m unittest discover -s tests -v
```
