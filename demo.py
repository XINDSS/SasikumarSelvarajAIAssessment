"""Standalone demonstration of the course waitlist service."""

from course_waitlist import CourseOffering


def print_snapshot(offering: CourseOffering) -> None:
    enrolled, waitlist = offering.snapshot()
    print("  Enrolled:", ", ".join(sorted(enrolled)) or "(none)")
    print("  Waitlist:", " -> ".join(waitlist) or "(empty)")


def print_status(action: str, result: object) -> None:
    print(f"{action}: {result.status.value}")


def demonstrate_fifo_promotion() -> None:
    print("FIFO promotion")
    print("-" * 40)

    offering = CourseOffering(capacity=1)
    for learner_id in ("Alice", "Bob", "Charlie"):
        offering.set_prerequisite(learner_id, True)

    print_status("Alice enroll", offering.enroll("Alice"))
    print_status("Bob enroll", offering.enroll("Bob"))
    print_status("Charlie enroll", offering.enroll("Charlie"))
    print_snapshot(offering)

    drop_result = offering.drop("Alice")
    print_status("Alice drop", drop_result)
    print(f"  Promoted: {drop_result.promoted_learner or '(none)'}")
    print_snapshot(offering)


def demonstrate_ineligible_waiter_skip() -> None:
    print("\nIneligible waiter: skip and remove")
    print("-" * 40)

    offering = CourseOffering(capacity=1)
    for learner_id in ("Alice", "Bob", "Charlie"):
        offering.set_prerequisite(learner_id, True)

    offering.enroll("Alice")
    offering.enroll("Bob")
    offering.enroll("Charlie")
    offering.set_prerequisite("Bob", False)

    drop_result = offering.drop("Alice")
    print_status("Alice drop", drop_result)
    print(f"  Promoted: {drop_result.promoted_learner or '(none)'}")
    print(f"  Skipped: {', '.join(drop_result.skipped_learners) or '(none)'}")
    print_snapshot(offering)


def main() -> None:
    demonstrate_fifo_promotion()
    demonstrate_ineligible_waiter_skip()


if __name__ == "__main__":
    main()
