-- id: cis_live_tour_without_atoms
-- service: cis
-- compares: every live tour has at least one active atom of its own
-- needs_empty_queue: yes
-- repair: atomize the tours without atoms (admin route /atoms/atomize), then read why their a3_atomize job wrote none
-- datasets: atoms
SELECT count(*) AS count
FROM gold_aa_internal.published_tours pt
WHERE pt.master_status = 'active'
  AND pt.deleted_at IS NULL
  AND NOT EXISTS (
      SELECT 1 FROM acp_contract.tour_atoms a
      WHERE a.tour_id = pt.tour_id AND NOT a.deleted AND NOT a.is_empty_marker)
