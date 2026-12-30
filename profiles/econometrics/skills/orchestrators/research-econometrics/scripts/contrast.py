"""Compare two compatible estimates using their joint sampling covariance."""
import json
import math
import sys


def compare(row):
    keys = ("first", "second", "se_first", "se_second")
    values = [row.get(k) for k in keys]
    cov = row.get("covariance")
    if any(type(x) not in (int, float) or not math.isfinite(x)
           for x in values + ([] if cov is None else [cov])):
        raise ValueError("finite estimates, standard errors and covariance required")
    a, b, sa, sb = values
    if min(sa, sb) < 0:
        raise ValueError("negative standard error")
    if row.get("compatible") is not True:
        return {"status": "check units, estimands and direction"}
    delta = a - b
    if not math.isfinite(delta):
        raise ValueError("rescale estimates")
    result = {"first_minus_second": delta}
    if cov is None:
        return dict(result, status="joint uncertainty unavailable")
    if not str(row.get("covariance_basis") or "").strip():
        raise ValueError("report the source of the covariance or justify independence")
    limit = sa * sb
    if not math.isfinite(limit) or abs(cov) > limit:
        raise ValueError("invalid covariance or scale")
    se = math.hypot(sa - sb, math.sqrt(limit - cov) * math.sqrt(2))
    if not math.isfinite(se):
        raise ValueError("rescale standard errors")
    return dict(result, se_difference=se, status="verify joint estimator and sampling design")


if __name__ == "__main__":
    print(json.dumps(compare(json.load(sys.stdin)), allow_nan=False))
