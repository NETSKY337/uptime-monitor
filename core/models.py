from datetime import datetime, timezone
from urllib import parse
from core.exceptions import InvalidTargetConfigError


class TargetService:
    def __init__(self,
        name: str,
        url: str,
        interval_sec: int | float,
        timeout_sec: int | float,
        expected_status: int = 200,
        slow_threshold_ms: int | float = 500.0):

        self.name = name
        self.url = url
        self.interval_sec = interval_sec
        self.timeout_sec = timeout_sec
        self.expected_status = expected_status
        self.slow_threshold_ms = slow_threshold_ms

    def __repr__(self):
        return f"TargetService(name={self.name!r}, url={self.url!r}, interval={self.interval_sec}s)"

    @property
    def name(self):
        return self._name
    @property
    def url(self):
        return self._url
    @property
    def interval_sec(self):
        return self._interval_sec
    @property
    def timeout_sec(self):
        return self._timeout_sec
    @property
    def expected_status(self):
        return self._expected_status
    @property
    def slow_threshold_ms(self):
        return self._slow_threshold_ms

    @name.setter
    def name(self, name):
        if type(name) == str:
            if name.strip() == '':
                raise InvalidTargetConfigError("Name is empty")
        else:
            raise InvalidTargetConfigError("Name is not a string")
        self._name = name

    @url.setter
    def url(self, url):
        url_address = ["http", "https"]
        if type(url) == str:
            parse_url = parse.urlparse(url)
            if parse_url.scheme not in url_address or parse_url.netloc == '':
                raise InvalidTargetConfigError("Url not is correct format")
        else:
            raise InvalidTargetConfigError("Url is not a string")
        self._url = url

    @interval_sec.setter
    def interval_sec(self, interval_sec):
        if type(interval_sec) in (int, float):
            if interval_sec <= 0.0:
                raise InvalidTargetConfigError("interval_sec is less 0")
        else:
            raise InvalidTargetConfigError("interval_sec is not a number")
        if hasattr(self, 'timeout_sec'):
            if interval_sec <= self.timeout_sec:
                raise InvalidTargetConfigError("timeout_sec is more interval_sec")
        self._interval_sec = interval_sec

    @timeout_sec.setter
    def timeout_sec(self, timeout_sec):
        if type(timeout_sec) in (int, float):
            if timeout_sec <= 0.0:
                raise InvalidTargetConfigError("timeout_sec be more 0")
        else:
            raise InvalidTargetConfigError("timeout_sec is not a number")
        if timeout_sec >= self.interval_sec:
            raise InvalidTargetConfigError("timeout_sec is too high")
        self._timeout_sec = timeout_sec

    @expected_status.setter
    def expected_status(self, expected_status):
        if type(expected_status) == int:
            if expected_status < 100 or expected_status > 599:
                raise InvalidTargetConfigError("expected_status must be between 100 and 599")
        else:
            raise InvalidTargetConfigError("expected_status is not a number")
        self._expected_status = expected_status

    @slow_threshold_ms.setter
    def slow_threshold_ms(self, slow_threshold_ms):
        if type(slow_threshold_ms) in (int, float):
            if slow_threshold_ms <= 0:
                raise InvalidTargetConfigError("slow_threshold_ms is less than 0")
        else:
            raise InvalidTargetConfigError("slow_threshold_ms is not a number")
        self._slow_threshold_ms = slow_threshold_ms

class CheckResult:
    def __init__(self,
        service_name: str,
        is_up: bool,
        status_code: int | None,
        latency_ms: float,
        error_message: str | None = None,
        checked_at: datetime | None = None,
        slow_threshold_ms: float = 500.0):

        self.service_name = service_name
        self.is_up = is_up
        self.status_code = status_code
        self.latency_ms = latency_ms
        self.error_message = error_message
        self.checked_at = checked_at
        self.slow_threshold_ms = slow_threshold_ms

    @property
    def checked_at(self):
        return self._checked_at
    @property
    def is_degraded(self) -> bool:
        return self.is_up is True and self.latency_ms > self.slow_threshold_ms
    @property
    def status_label(self) -> str:
        if not self.is_up:
            return "DOWN"
        if self.is_degraded:
            return "DEGRADED"
        return "UP"
    @checked_at.setter
    def checked_at(self, checked_at):
        if checked_at is None:
            self._checked_at = datetime.now(timezone.utc)
            return None
        if type(checked_at) != datetime:
            raise InvalidTargetConfigError("checked_at is not a datetime object")
        if checked_at.tzinfo is not None and checked_at.tzinfo.utcoffset(checked_at) is not None:
            self._checked_at = checked_at
        else:
            raise InvalidTargetConfigError("checked_at is easy datetime.now()")