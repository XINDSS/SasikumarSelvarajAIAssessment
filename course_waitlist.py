"""In-memory enrollment and FIFO waitlist service for one course offering."""

from collections import deque
from dataclasses import dataclass
from enum import Enum
from threading import Lock


class EnrollmentStatus(str, Enum):
    ENROLLED = "enrolled"
    WAITLISTED = "waitlisted"
    ALREADY_ENROLLED = "already_enrolled"
    ALREADY_WAITLISTED = "already_waitlisted"
    INELIGIBLE = "ineligible"


class DropStatus(str, Enum):
    DROPPED = "dropped"
    NOT_ENROLLED = "not_enrolled"


@dataclass(frozen=True)
class EnrollmentResult:
    status: EnrollmentStatus


@dataclass(frozen=True)
class DropResult:
    status: DropStatus
    promoted_learner: str | None = None
    skipped_learners: tuple[str, ...] = ()


class CourseOffering:
    """Thread-safe state for a single offering.

    Prerequisite completion is maintained as a per-learner snapshot. Learners
    must satisfy it when requesting enrollment; if a waitlisted learner later
    becomes ineligible, they are removed when promotion reaches them.
    """

    def __init__(self, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")

        self._capacity = capacity
        self._enrolled: set[str] = set()
        self._waitlist: deque[str] = deque()
        self._prerequisites: dict[str, bool] = {}
        self._lock = Lock()

    def set_prerequisite(self, learner_id: str, satisfied: bool) -> None:
        learner_id = self._validate_learner_id(learner_id)
        if not isinstance(satisfied, bool):
            raise ValueError("satisfied must be a boolean")

        with self._lock:
            self._prerequisites[learner_id] = satisfied

    def enroll(self, learner_id: str) -> EnrollmentResult:
        learner_id = self._validate_learner_id(learner_id)

        with self._lock:
            if learner_id in self._enrolled:
                return EnrollmentResult(EnrollmentStatus.ALREADY_ENROLLED)
            if learner_id in self._waitlist:
                return EnrollmentResult(EnrollmentStatus.ALREADY_WAITLISTED)
            if not self._prerequisites.get(learner_id, False):
                return EnrollmentResult(EnrollmentStatus.INELIGIBLE)

            if len(self._enrolled) < self._capacity:
                self._enrolled.add(learner_id)
                return EnrollmentResult(EnrollmentStatus.ENROLLED)

            self._waitlist.append(learner_id)
            return EnrollmentResult(EnrollmentStatus.WAITLISTED)

    def drop(self, learner_id: str) -> DropResult:
        learner_id = self._validate_learner_id(learner_id)

        with self._lock:
            if learner_id not in self._enrolled:
                return DropResult(DropStatus.NOT_ENROLLED)

            self._enrolled.remove(learner_id)
            skipped: list[str] = []
            while self._waitlist:
                candidate = self._waitlist.popleft()
                if self._prerequisites.get(candidate, False):
                    self._enrolled.add(candidate)
                    return DropResult(
                        DropStatus.DROPPED,
                        promoted_learner=candidate,
                        skipped_learners=tuple(skipped),
                    )
                skipped.append(candidate)

            return DropResult(
                DropStatus.DROPPED,
                skipped_learners=tuple(skipped),
            )

    def snapshot(self) -> tuple[frozenset[str], tuple[str, ...]]:
        """Return a consistent, immutable view of enrollment and queue state."""
        with self._lock:
            return frozenset(self._enrolled), tuple(self._waitlist)

    @staticmethod
    def _validate_learner_id(learner_id: str) -> str:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise ValueError("learner_id must be a non-empty string")
        return learner_id


if __name__ == "__main__":
    course = CourseOffering(capacity=1)

    for learner_id in ("Alice", "Bob", "Charlie"):
        course.set_prerequisite(learner_id, True)

    print("Enroll Alice:", course.enroll("Alice"))
    print("Enroll Bob:", course.enroll("Bob"))
    print("Enroll Charlie:", course.enroll("Charlie"))
    print("Snapshot:", course.snapshot())

    print("Drop Alice:", course.drop("Alice"))
    print("Snapshot:", course.snapshot())
