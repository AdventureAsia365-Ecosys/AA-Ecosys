-- id: crm_tour_without_body
-- service: crm
-- compares: every tour the agencies see in the CRM has its days
-- needs_empty_queue: yes
-- repair: queue one crm_catalog_sync run; still empty: the CIS itinerary has no readable day headings
-- datasets: CRM tour references
SELECT r.bad AS count
FROM (
SELECT count(*) AS bad, (array_agg(c.source_id ORDER BY c.source_id))[1:10] AS examples
FROM crm.aa_catalog_tour c
WHERE c.source_system = 'cis'
AND c.served_state = 'served'
AND (c.body IS NULL OR jsonb_typeof(c.body -> 'days') IS DISTINCT
FROM 'array' OR jsonb_array_length(CASE WHEN jsonb_typeof(c.body -> 'days') = 'array' THEN c.body -> 'days' ELSE '[]'::jsonb END) = 0 OR c.body ->> 'content_hash' IS DISTINCT
FROM c.content_hash)
) r
