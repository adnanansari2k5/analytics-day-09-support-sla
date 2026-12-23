# Day 09 · Support ticket SLA audit

How many 24-hour resolution breaches disappear when a report only counts closed tickets?

![Late resolutions and overdue backlog by queue](breaches.png)

At hour 168, 146 tickets had closed late. Another 39 remained unresolved past the deadline. A closed-only report misses **39 / 185 = 21.1%** of known breaches. Of 78 open tickets, the other 39 were still within target. Technical accounts for 22 of the overdue cases. Review its oldest unresolved tickets first.

## Reproduce

Use Python 3.10+ in this folder. Run `python -m pip install matplotlib` then `python analysis.py`. The script generates 600 synthetic records in SQLite with seed 19, runs audit.sql and writes results.csv and breaches.png. A failed assertion stops the run.

The query measures elapsed hours through closure or the snapshot, whichever occurs first. Exactly 24 hours meets target. Tests cover the boundary, missing and future closures, future arrivals and reconciliation against an independent count.

## Limits

Queue-specific resolution times are simulated. This single week starts with no backlog and ignores business calendars, priority and reopened tickets. Some open cases may breach later. The 21.1% measures missed breaches, not the percentage of all tickets that were late.

Created with AI assistance for SQL practice. No customer or employer data.
