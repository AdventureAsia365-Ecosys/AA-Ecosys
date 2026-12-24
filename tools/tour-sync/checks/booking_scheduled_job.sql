-- id: booking_scheduled_job
-- service: booking
-- compares: the newest run of the Booking job bk_tour_sync_check (every 15 minutes) passed every Booking tour sync check
-- needs_empty_queue: yes
-- repair: read the failing check in AA-Booking backend/app/ops/tour_sync_checks/<id>.sql (its repair line); a failed run: its error on the Booking Jobs page
-- datasets: Booking trip plans and prices, TripPlanner pages and saved trips, catalogue
-- reads: job
SELECT j.status,
       to_char(COALESCE((j.progress ->> 'attempt_started_at')::timestamptz, j.started_at) AT TIME ZONE 'UTC',
               'YYYYMMDD"T"HH24MISS') AS run_at,
       c.id,
       c.count,
       c.gate,
       c.datasets
FROM (SELECT status, started_at, progress, result
      FROM booking.job
      WHERE kind = 'bk_tour_sync_check'
        AND status IN ('succeeded', 'failed')
      ORDER BY finished_at DESC NULLS LAST
      LIMIT 1) j
LEFT JOIN LATERAL jsonb_to_recordset(CASE WHEN j.status = 'succeeded' THEN j.result -> 'checks' ELSE '[]'::jsonb END)
     AS c(id text, count bigint, gate boolean, datasets text) ON true
