"""Boundary for the existing read-only latest meter endpoint."""
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
import math
import re
from zoneinfo import ZoneInfo

import requests

from .const import API_URL

ZONE = ZoneInfo("Asia/Shanghai")
FMT = "%Y-%m-%d %H:%M:%S"


def now_local():
    return datetime.now(ZONE).replace(tzinfo=None, microsecond=0)


class Failure(Exception):
    def __init__(self, code, delay=None):
        super().__init__(code)
        self.code = code
        self.delay = delay


def _retry(header):
    try:
        if header and not header.isdecimal():
            delay = math.ceil(parsedate_to_datetime(header).timestamp() - datetime.now().timestamp())
        else:
            delay = int(header)
        return min(86400, max(60, delay))
    except (TypeError, ValueError, OverflowError, OSError):
        return 3600


def parse(body, now):
    if not isinstance(body, dict) or "status" not in body:
        raise Failure("invalid")
    if str(body["status"]) != "1":
        msg = str(body.get("msg", ""))[:256]
        if re.search(r"登录失效|请重新登录|未登录|登录已过期|令牌过期|token.{0,10}(?:过期|失效|无效|expired|invalid)", msg, re.I):
            raise Failure("auth")
        raise Failure("service")
    data = body.get("data")
    if not isinstance(data, dict):
        raise Failure("invalid")
    try:
        raw = data["dataTime"]
        if not isinstance(raw, str) or not re.match(r"^\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d", raw):
            raise ValueError
        stamp = datetime.fromisoformat(raw)
        if stamp.tzinfo:
            stamp = stamp.astimezone(ZONE).replace(tzinfo=None)
        if stamp > now + timedelta(minutes=10) or stamp.year < 2000:
            raise ValueError
        values = [data["gas"], data["effeGas"]]
        if any(isinstance(v, bool) or not math.isfinite(float(v)) for v in values):
            raise ValueError
        total, balance = map(float, values)
        if total < 0:
            raise ValueError
    except (KeyError, ValueError, TypeError, OverflowError):
        raise Failure("invalid") from None
    return {"time": stamp.strftime(FMT), "gas": total, "balance": balance}


def fetch(auth):
    try:
        response = requests.post(
            API_URL, data={"icCardCode": auth["ic_card_code"]},
            headers={"accessToken": auth["access_token"], "accessFrom": "yphpaymp",
                     "userId": auth["user_id"], "platform": "mp-weixin",
                     "Content-Type": "application/x-www-form-urlencoded"},
            timeout=(5, 15), allow_redirects=False,
        )
        status = response.status_code
        if status in (401, 403):
            raise Failure("auth")
        if status == 429 or (status == 503 and "Retry-After" in response.headers):
            raise Failure("limited", _retry(response.headers.get("Retry-After")))
        if status != 200:
            raise Failure("service")
        return parse(response.json(), now_local())
    except (requests.exceptions.JSONDecodeError, ValueError, KeyError, UnicodeError):
        raise Failure("invalid") from None
    except (requests.RequestException, OSError):
        raise Failure("network") from None


def validate(sample, previous):
    """Quarantine suspect totals instead of polluting long-term statistics."""
    if not previous:
        return
    gap = datetime.fromisoformat(sample["time"]) - datetime.fromisoformat(previous["time"])
    if gap < timedelta():
        raise Failure("rollback")
    diff = sample["gas"] - previous["gas"]
    if diff < -0.000001 or diff > 20 * max(1, gap.total_seconds() / 86400):
        raise Failure("anomaly")
