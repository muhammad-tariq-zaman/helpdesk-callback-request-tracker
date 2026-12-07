# helpdesk-callback-request-tracker

Track helpdesk callback requests from a CSV: callbacks within 30 minutes are ON TIME, slower ones LATE, and unanswered requests are OVERDUE after 60 minutes or WAITING before that.

Sample input is included (sample-callbacks.csv).

## How to run

```sh
python3 main.py sample-callbacks.csv --as-of 2026-11-22T12:00
```

## Example output

```
Callback requests as of 2026-11-22 12:00: 6 requests
CB-103 Hassan Raza: OVERDUE (waiting 120 minutes, no callback yet)
CB-104 Ayesha Noor: WAITING (waiting 30 minutes)
CB-106 Fatima Zahra: LATE (called back after 91 minutes) by usman.ali
CB-102 Sara Malik: LATE (called back after 45 minutes) by bilal.hussain
CB-105 Usman Tariq: ON TIME (called back after 30 minutes) by hina.raza
CB-101 Ali Ahmed: ON TIME (called back after 20 minutes) by sara.khan
1 overdue, 1 waiting, 2 late, 2 on time.
Average callback delay: 46 minutes across 4 completed request(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
