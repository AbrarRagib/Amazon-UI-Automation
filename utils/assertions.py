"""
Soft assertions: collect every failure in a check-list style validation
test, then fail once at the end with a full summary - so a single broken
footer link doesn't hide nine other problems.
"""
from utils.logger import get_logger

log = get_logger("soft-assert")


class SoftAssert:
    def __init__(self) -> None:
        self._errors: list[str] = []

    def check(self, condition: bool, message: str) -> None:
        if condition:
            log.info("PASS: %s", message)
        else:
            log.error("FAIL: %s", message)
            self._errors.append(message)

    def check_equal(self, actual, expected, message: str) -> None:
        self.check(actual == expected, f"{message} | expected={expected!r} actual={actual!r}")

    def check_in(self, member, container, message: str) -> None:
        self.check(member in container, f"{message} | {member!r} not found")

    def check_almost_equal(self, actual: float, expected: float, message: str, tolerance: float = 0.01) -> None:
        self.check(abs(actual - expected) <= tolerance,
                   f"{message} | expected~{expected} actual={actual}")

    def assert_all(self) -> None:
        if self._errors:
            summary = "\n".join(f"  {i}. {e}" for i, e in enumerate(self._errors, 1))
            raise AssertionError(f"{len(self._errors)} soft assertion(s) failed:\n{summary}")
