"""Track helpdesk callback requests, from a CSV.

Usage: python3 main.py sample-callbacks.csv [--as-of YYYY-MM-DDTHH:MM]
The CSV holds: request_id, user, phone, requested_at, called_back_at,
agent (times as YYYY-MM-DD HH:MM). A completed callback is ON TIME
when it happened within 30 minutes of the request and LATE after
that. A request with no callback yet is OVERDUE when it has waited
more than 60 minutes as of --as-of (default: now) and WAITING before
that. Overdue requests come first, then waiting, late and on-time
ones. The average callback delay of completed requests is shown at
the end. Rows with unreadable times are reported and skipped.
"""
import argparse
import csv
import sys
from datetime import datetime

ON_TIME_MINUTES = 30
OVERDUE_MINUTES = 60
TIME_FORMAT = "%Y-%m-%d %H:%M"


def load_requests(path):
    requests = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                requested = datetime.strptime(row["requested_at"].strip(),
                                              TIME_FORMAT)
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            raw_called = (row.get("called_back_at") or "").strip()
            called = None
            if raw_called:
                try:
                    called = datetime.strptime(raw_called, TIME_FORMAT)
                except ValueError:
                    skipped += 1
                    continue
            requests.append({
                "request_id": row["request_id"], "user": row["user"],
                "phone": row["phone"], "requested": requested,
                "called": called,
                "agent": (row.get("agent") or "").strip(),
            })
    return requests, skipped


def delay_minutes(request):
    if request["called"] is None:
        return None
    return int((request["called"] - request["requested"])
               .total_seconds() // 60)


def wait_minutes(request, as_of):
    return int((as_of - request["requested"]).total_seconds() // 60)


def verdict(request, as_of):
    delay = delay_minutes(request)
    if delay is None:
        waited = wait_minutes(request, as_of)
        if waited > OVERDUE_MINUTES:
            return ("OVERDUE", f"waiting {waited} minutes, no callback yet")
        return ("WAITING", f"waiting {waited} minutes")
    if delay <= ON_TIME_MINUTES:
        return ("ON TIME", f"called back after {delay} minutes")
    return ("LATE", f"called back after {delay} minutes")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="callback requests CSV file")
    parser.add_argument("--as-of", default=None,
                        help="reference time YYYY-MM-DDTHH:MM (default: now)")
    args = parser.parse_args(argv)
    as_of = datetime.fromisoformat(args.as_of) if args.as_of else datetime.now()
    requests, skipped = load_requests(args.path)
    results = [(r, *verdict(r, as_of)) for r in requests]
    order = {"OVERDUE": 0, "WAITING": 1, "LATE": 2, "ON TIME": 3}

    def sort_key(result):
        request, label, _detail = result
        if request["called"] is None:
            return (order[label], -wait_minutes(request, as_of),
                    request["request_id"])
        return (order[label], -delay_minutes(request),
                request["request_id"])

    results.sort(key=sort_key)
    print(f"Callback requests as of {as_of.strftime(TIME_FORMAT)}: "
          f"{len(results)} requests")
    for request, label, detail in results:
        agent = f" by {request['agent']}" if request["agent"] else ""
        print(f"{request['request_id']} {request['user']}: {label}"
              f" ({detail}){agent}")
    counts = {v: sum(1 for _, label, _ in results if label == v)
              for v in order}
    completed = [delay_minutes(r) for r, _, _ in results
                 if delay_minutes(r) is not None]
    average = round(sum(completed) / len(completed)) if completed else 0
    print(f"{counts['OVERDUE']} overdue, {counts['WAITING']} waiting, "
          f"{counts['LATE']} late, {counts['ON TIME']} on time.")
    print(f"Average callback delay: {average} minutes across "
          f"{len(completed)} completed request(s).")
    if skipped:
        print(f"Skipped {skipped} row(s) with unreadable times.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
