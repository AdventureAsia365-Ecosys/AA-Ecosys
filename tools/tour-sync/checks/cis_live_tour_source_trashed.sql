-- id: cis_live_tour_source_trashed
-- service: cis
-- compares: no tour is live while its source tour is trashed, deleted or gone
-- needs_empty_queue: yes
-- repair: deactivate the Master, or restore the source tour when it was trashed by mistake
SELECT count(*) AS count
FROM gold_aa_internal.published_tours pt
LEFT JOIN silver_aa_internal.raw_tours rt ON rt.tour_id = pt.tour_id
WHERE pt.master_status = 'active'
  AND pt.deleted_at IS NULL
  AND (rt.tour_id IS NULL OR rt.deleted_at IS NOT NULL OR rt.source_status = 'trashed')
