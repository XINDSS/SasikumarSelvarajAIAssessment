import unittest
from concurrent.futures import ThreadPoolExecutor

from course_waitlist import (
    CourseOffering,
    DropStatus,
    EnrollmentStatus,
)


class CourseOfferingTests(unittest.TestCase):
    def make_offering(self, capacity=1, eligible=()):
        offering = CourseOffering(capacity)
        for learner_id in eligible:
            offering.set_prerequisite(learner_id, True)
        return offering

    def test_enrolls_when_capacity_is_available(self):
        offering = self.make_offering(capacity=2, eligible=("a",))

        result = offering.enroll("a")

        self.assertEqual(result.status, EnrollmentStatus.ENROLLED)
        self.assertEqual(offering.snapshot(), (frozenset({"a"}), ()))

    def test_full_offering_adds_eligible_learner_to_waitlist(self):
        offering = self.make_offering(eligible=("a", "b"))
        offering.enroll("a")

        result = offering.enroll("b")

        self.assertEqual(result.status, EnrollmentStatus.WAITLISTED)
        self.assertEqual(offering.snapshot(), (frozenset({"a"}), ("b",)))

    def test_duplicate_enrollment_does_not_duplicate_records(self):
        offering = self.make_offering(eligible=("a", "b"))
        offering.enroll("a")
        offering.enroll("b")

        self.assertEqual(offering.enroll("a").status, EnrollmentStatus.ALREADY_ENROLLED)
        self.assertEqual(
            offering.enroll("b").status, EnrollmentStatus.ALREADY_WAITLISTED
        )
        self.assertEqual(offering.snapshot(), (frozenset({"a"}), ("b",)))

    def test_drop_promotes_waitlisted_learners_in_fifo_order(self):
        offering = self.make_offering(
            capacity=2, eligible=("a", "b", "c", "d")
        )
        offering.enroll("a")
        offering.enroll("b")
        offering.enroll("c")
        offering.enroll("d")

        first_drop = offering.drop("a")
        second_drop = offering.drop("b")

        self.assertEqual(first_drop.promoted_learner, "c")
        self.assertEqual(second_drop.promoted_learner, "d")
        self.assertEqual(offering.snapshot(), (frozenset({"c", "d"}), ()))

    def test_concurrent_enrollment_never_exceeds_capacity(self):
        learner_ids = tuple("learner-{}".format(index) for index in range(20))
        offering = self.make_offering(capacity=3, eligible=learner_ids)

        with ThreadPoolExecutor(max_workers=10) as executor:
            list(executor.map(offering.enroll, learner_ids))

        enrolled, waitlist = offering.snapshot()
        self.assertEqual(len(enrolled), 3)
        self.assertEqual(len(waitlist), 17)
        self.assertEqual(len(set(waitlist)), len(waitlist))

    def test_ineligible_learner_cannot_enroll_or_wait(self):
        offering = self.make_offering()

        result = offering.enroll("a")

        self.assertEqual(result.status, EnrollmentStatus.INELIGIBLE)
        self.assertEqual(offering.snapshot(), (frozenset(), ()))

    def test_newly_ineligible_waitlisted_learner_is_skipped(self):
        offering = self.make_offering(eligible=("a", "b", "c"))
        offering.enroll("a")
        offering.enroll("b")
        offering.enroll("c")
        offering.set_prerequisite("b", False)

        result = offering.drop("a")

        self.assertEqual(result.promoted_learner, "c")
        self.assertEqual(result.skipped_learners, ("b",))
        self.assertEqual(offering.snapshot(), (frozenset({"c"}), ()))

    def test_invalid_requests_and_repeated_drops_preserve_state(self):
        offering = self.make_offering(eligible=("a",))
        offering.enroll("a")

        with self.assertRaises(ValueError):
            offering.enroll(" ")
        with self.assertRaises(ValueError):
            offering.drop("")
        with self.assertRaises(ValueError):
            CourseOffering(0)

        first_drop = offering.drop("a")
        after_first_drop = offering.snapshot()
        second_drop = offering.drop("a")

        self.assertEqual(first_drop.status, DropStatus.DROPPED)
        self.assertEqual(second_drop.status, DropStatus.NOT_ENROLLED)
        self.assertEqual(offering.snapshot(), after_first_drop)

    def test_drop_from_empty_queue_leaves_seat_open(self):
        offering = self.make_offering(eligible=("a",))
        offering.enroll("a")

        result = offering.drop("a")

        self.assertEqual(result.status, DropStatus.DROPPED)
        self.assertIsNone(result.promoted_learner)
        self.assertEqual(offering.snapshot(), (frozenset(), ()))


if __name__ == "__main__":
    unittest.main()
