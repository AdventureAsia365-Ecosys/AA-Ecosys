-- id: cis_agency_copy_not_marked
-- service: cis
-- compares: every agency copy older than the text of its tour carries a source-changed mark, also when Replace made the tour a new version
-- needs_empty_queue: yes
-- repair: POST /admin/quality/lineage/fanout/{tour_id}/recheck with source_kind master and dry_run false ($0, marks only) for the tours in examples
-- datasets: agencies' rewritten copies
WITH live AS (
    SELECT rt.tour_id, rt.source_key, g.created_at AS text_at
    FROM gold_aa_internal.published_tours pt
    JOIN silver_aa_internal.raw_tours rt ON rt.tour_id = pt.tour_id
    JOIN silver_aa_internal.generated_content g ON g.id = pt.generated_content_id
    WHERE pt.tenant_id = '00000000-0000-0000-0000-000000000001'
      AND pt.master_status = 'active'
      AND pt.deleted_at IS NULL
      AND rt.source_status = 'active'
      AND rt.deleted_at IS NULL),
newest AS (
    SELECT DISTINCT ON (v.tenant_id, rt.source_key) v.id, rt.source_key, v.status, v.created_at
    FROM gold_aa_internal.tenant_tour_versions v
    JOIN gold_aa_internal.published_tours pt ON pt.id = v.published_tour_id
    JOIN silver_aa_internal.raw_tours rt ON rt.tour_id = pt.tour_id
    ORDER BY v.tenant_id, rt.source_key, v.created_at DESC, v.version_number DESC)
SELECT count(*) AS count, (array_agg(DISTINCT l.tour_id::text))[1:10] AS examples
FROM newest c
JOIN live l ON l.source_key = c.source_key
WHERE c.status NOT IN ('rejected', 'failed')
  AND l.text_at >= timestamptz '2026-12-15 00:00+00'
  AND c.created_at < l.text_at
  AND NOT EXISTS (
      SELECT 1 FROM shared.source_change_mark m
      WHERE m.object_kind = 't2' AND m.object_id = c.id AND m.source_kind = 'master' AND m.changed_at >= l.text_at)
