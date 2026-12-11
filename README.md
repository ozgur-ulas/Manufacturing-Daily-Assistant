# Synthetic sample data

Generated example records for a fictitious assembly line. All records are fabricated.

- `production.csv`: `date` (YYYY-MM-DD), `station`, `actual_units`, `target_units`, `scrap_units`. `actual_units` includes scrap units; good units = actual - scrap.
- `downtime.csv`: `event_id`, `timestamp` (local naive ISO datetime), `station`, `reason`, `duration_min`.
- `maintenance.csv`: `action_id`, `station`, `issue`, `action`, `status` (`Open`, `In Progress`, `Closed`), `due_date` (YYYY-MM-DD).

For this demo, output totals across stations are **station operations**, not unique finished units. Do not interpret their sum as finished-line throughput. Event counts are not automatically unique failures.
