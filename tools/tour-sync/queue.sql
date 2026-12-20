-- id: queue
-- service: cis
-- compares: background jobs that still change tours or rebuild what is derived from them (queued or running)
-- needs_empty_queue: no
-- repair: wait until these jobs have ended, then plan again
SELECT count(*) AS count
FROM shared.job
WHERE status IN ('queued', 'running')
  AND kind IN ('s1_rewrite', 's1_batch_ingest', 's1_seo_prefetch', 'llm_batch', 'revalidate', 'a3_atomize',
               'source_fanout', 'recompute', 'segment_research', 'place_extract', 'place_geocode', 'place_relocate',
               'place_dedupe', 'place_shape', 'place_embed_fill', 'place_cards_build', 'tour_graph_build', 'photo_sync',
               'photo_match', 'photo_destination_match', 'tour_retirement_fanout',
               'tour_place_read_refresh')
