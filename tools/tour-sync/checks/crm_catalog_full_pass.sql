-- id: crm_catalog_full_pass
-- service: crm
-- compares: the CRM read the whole AA catalogue after the last tour change, so no live tour is missing there
-- needs_empty_queue: yes
-- repair: wait for the next hourly crm_catalog_sync; a pass that never ends: its result says partial, read crm.aa_catalog_state
-- datasets: CRM tour references
-- reads: job
SELECT 'succeeded' AS status,
       to_char(p.pass_start AT TIME ZONE 'UTC', 'YYYYMMDD"T"HH24MISS') AS run_at,
       'crm_catalog_full_pass' AS id,
       0 AS count,
       true AS gate,
       'CRM tour references' AS datasets
FROM (SELECT min(COALESCE((r.progress ->> 'attempt_started_at')::timestamptz, r.started_at)) AS pass_start
      FROM crm.job r,
           (SELECT max(finished_at) FILTER (WHERE rn = 1) AS last_done,
                   COALESCE(max(finished_at) FILTER (WHERE rn = 2), '-infinity') AS done_before
            FROM (SELECT finished_at, row_number() OVER (ORDER BY finished_at DESC) AS rn
                  FROM crm.job
                  WHERE kind = 'crm_catalog_sync' AND status = 'succeeded' AND result ->> 'status' = 'pass_done') d) b
      WHERE r.kind = 'crm_catalog_sync' AND r.status = 'succeeded'
        AND r.finished_at > b.done_before AND r.finished_at <= b.last_done) p
WHERE p.pass_start IS NOT NULL
