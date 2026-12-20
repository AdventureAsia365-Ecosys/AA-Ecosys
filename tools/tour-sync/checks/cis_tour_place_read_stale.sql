-- id: cis_tour_place_read_stale
-- service: cis
-- compares: the stored places TripPlanner's country pages read (gold_aa_internal.tour_place_read) are, tour by tour, the catalog.v_tour_place rows that resolved to a destination
-- needs_empty_queue: yes
-- repair: wait for the CIS job tour_place_read_refresh (queued after every publish and every new tour graph); when the last one failed, retry it on the CIS Jobs page
-- datasets: places, catalogue
WITH v AS (
    SELECT p.tour_id,
           md5(string_agg(ROW(p.day_number, p.destination_id, p.destination_name, p.lat, p.lng,
                              COALESCE(p.activity_types, ARRAY[]::text[]), p.located_by, p.precision)::text,
                          E'\n' ORDER BY p.day_number NULLS LAST, p.position)) AS h
    FROM catalog.v_tour_place p
    WHERE p.destination_id IS NOT NULL
    GROUP BY p.tour_id),
s AS (
    SELECT r.tour_id,
           md5(string_agg(ROW(r.day_number, r.destination_id, r.destination_name, r.lat, r.lng, r.activity_types,
                              r.located_by, r.precision)::text, E'\n' ORDER BY r.ord)) AS h
    FROM gold_aa_internal.tour_place_read r
    GROUP BY r.tour_id)
SELECT count(*) AS count
FROM v FULL JOIN s ON s.tour_id = v.tour_id
WHERE v.h IS DISTINCT FROM s.h
