"""What counts as a change of tour data, as data (AA-1428). Read by tour_change_guard.py; add a row here, not code.

Every row carries an example that must mark a change; test_tour_change_guard.py runs each one, and its dry or read-only
twin where the row has one. Route names: AA-CIS-App api/routers; tables: docs/architecture/db-schema-reference.md.
"""

from __future__ import annotations

import re
from typing import NamedTuple

# The data derived from tours, by what the change touched. The hook names these in its one line.
TEXT = ("atoms", "segments", "scores", "routes", "places", "geocode", "tour graph", "photos", "catalogue",
        "TripPlanner pages and saved trips", "Booking trip plans and prices", "CRM tour references",
        "agencies' rewritten copies")
PLACES = ("routes", "places", "geocode", "tour graph", "photos", "catalogue", "TripPlanner pages and saved trips")
PHOTOS = ("photos", "places", "catalogue", "TripPlanner pages and saved trips", "CRM tour references")
LIVE = ("atoms", "places", "tour graph", "catalogue", "TripPlanner pages and saved trips",
        "Booking trip plans and prices", "CRM tour references", "agencies' rewritten copies")

ID = r"[^\s/]+"  # one path part: an id, `${id}`, `{tour_id}`


class Route(NamedTuple):
    """A staff route that changes tours. `dry_default`: the route only writes when the body says dry_run = false."""

    kind: str
    methods: str
    path: str
    datasets: tuple[str, ...]
    example: str  # method and path
    dry_default: bool = False


ROUTES = (
    Route("rewrite", "POST", r"/run-(?:tour(?:-async)?|batch)\b", TEXT, "POST /run-tour-async"),
    Route("rewrite", "POST", r"/s1-batch/submit\b", TEXT, "POST /s1-batch/submit"),
    Route("rewrite", "POST", r"/ai-gateway/batches(?![/\w-])", TEXT, "POST /ai-gateway/batches"),
    Route("edit", "POST", rf"/tour-versions/{ID}/sentences/apply\b", TEXT, "POST /tour-versions/${id}/sentences/apply"),
    Route("edit", "POST", rf"/tours/{ID}/(?:draft|fact-draft)/publish\b", TEXT, "POST /tours/${id}/draft/publish"),
    Route("edit", "POST", rf"/tours/{ID}/versions/{ID}/promote\b", TEXT, "POST /tours/${id}/versions/${n}/promote"),
    Route("edit", "PATCH", rf"/tours/{ID}/(?:raw|country|generated/{ID})(?![/\w-])", TEXT, "PATCH /tours/${id}/raw"),
    Route("publish", "POST", rf"/review-queue/(?:approve-batch|{ID}/(?:approve|publish|supersede))\b", TEXT,
          "POST /review-queue/${id}/approve"),
    Route("import", "POST", r"/ingest(?:-s3|/commit)\b", TEXT, "POST /ingest-s3"),
    Route("import", "POST", rf"/upload-staging/{ID}/decide\b", TEXT, "POST /upload-staging/${id}/decide"),
    Route("import", "POST", r"/raw-tours/sheet-backfill\b", TEXT, "POST /raw-tours/sheet-backfill"),
    Route("live or retired", "PATCH", rf"/master/{ID}/(?:activate|deactivate|restore|status|trash)\b", LIVE,
          "PATCH /master/${id}/deactivate"),
    Route("live or retired", "PATCH|POST", rf"/tours/{ID}/(?:restore|trash|retire|go-live)\b", LIVE,
          "PATCH /tours/${id}/trash"),
    Route("live or retired", "POST", rf"/raw-tours/{ID}/set-active\b", LIVE, "POST /raw-tours/${id}/set-active"),
    Route("live or retired", "DELETE", rf"/raw-tours/{ID}", LIVE, "DELETE /raw-tours/${id}"),
    Route("atoms", "POST", r"/atoms/atomize\b", TEXT, "POST /atoms/atomize"),
    Route("atoms", "PATCH", rf"/atoms/{ID}", TEXT, "PATCH /atoms/${id}"),
    Route("places", "POST", r"/places/(?:relocate|dedupe/run|shapes/backfill)\b", PLACES,
          "POST /places/relocate", True),
    Route("places", "POST", r"/places/backfill\b", PLACES, "POST /places/backfill"),
    Route("places", "POST", rf"/place-cards/(?:build|rebuild|{ID}/merge)\b", PLACES, "POST /place-cards/rebuild"),
    Route("places", "PATCH", rf"/place-cards/{ID}", PLACES, "PATCH /place-cards/${id}/facts"),
    Route("photos", "POST", rf"/photos/(?:match|sync|destination-match|sources/{ID}/sync|{ID}/assign|"
          rf"folders/{ID}/decision|sku-backfill|review/places/decision)(?![/\w-])", PHOTOS, "POST /photos/match"),
)

# The close of a rerun wave: not a change, the step that the hook holds while a check is owed. The SQL form is what an
# exec script with MODE=close runs.
WAVE_CLOSE = rf"/waves/{ID}/close\b"
WAVE_CLOSE_SQL = re.compile(r"(?i)\bupdate\s+shared\.rerun_wave\b[^;]{0,200}?'closed'")
# How a route of this file starts (`/tours`, `/waves`): a constant that holds one is read where it is used.
ROUTE_START = re.compile("(?:" + "|".join(sorted({re.match(r"/[\w-]+", r.path).group(0) for r in ROUTES} | {"/waves"}))
                         + ")")


class Code(NamedTuple):
    """Text in a script that writes tours without a staff route: SQL or a call of an app service."""

    kind: str
    pattern: str
    datasets: tuple[str, ...]
    example: str


# The background jobs that change tours or rebuild what is derived from them, by kind: the list of
# tools/tour-sync/queue.sql (test_check.py keeps the two equal).
JOB_KINDS = {
    "text": ("s1_rewrite", "s1_batch_ingest", "s1_seo_prefetch", "llm_batch", "revalidate", "source_fanout"),
    "atoms": ("a3_atomize", "recompute", "segment_research"),
    "places": ("place_extract", "place_geocode", "place_relocate", "place_dedupe", "place_shape", "place_embed_fill",
               "place_cards_build", "tour_graph_build"),
    "photos": ("photo_sync", "photo_match", "photo_destination_match"),
    "live or retired": ("tour_retirement_fanout",),
}
# Job modules whose name is not `<kind>_job`.
JOB_MODULES = {"places": ("place_cards_job", "tour_graph_job"), "live or retired": ("tour_retirement_jobs",)}
KIND_DATASETS = {"text": TEXT, "atoms": TEXT, "places": PLACES, "photos": PHOTOS, "live or retired": LIVE}


def _enqueues(kind: str) -> str:
    """A script puts such a job in the queue: enqueue(pool, '<kind>', ...), enqueue_<kind>(...), an INSERT into the job
    table, or any enqueue call in a script that imports the job's module (`place_cards_job.KIND`)."""
    names = "|".join(JOB_KINDS[kind])
    modules = "|".join((*JOB_KINDS[kind], *(f"{k}_job" for k in JOB_KINDS[kind]), *JOB_MODULES.get(kind, ())))
    return (rf"\benqueue\w*\s*\((?:(?!\)\s*\n)[^;]){{0,160}}?['\"](?:{names})['\"]|\benqueue_(?:{names})\s*\(|"
            rf"(?i:\binsert\s+into\s+shared\.job\b)[^;]{{0,400}}?['\"](?:{names})['\"]|"
            rf"(?s:\A(?=.*?\b(?:from|import)\b(?:[^\n(]*\([^)]*?|[^\n]*?)\b(?:{modules})\b).*?\benqueue\w*\s*\()")


_SQL = r"(?i)\b(?:insert\s+into|update|delete\s+from|merge\s+into|truncate(?:\s+table)?)\s+(?:only\s+)?"
CODE = (
    Code("text", _SQL + r"(?:silver_aa_internal\.(?:raw_tours|generated_content|quality_scores)|"
         r"gold_aa_internal\.(?:published_tours|tenant_tour_versions))\b", TEXT,
         "UPDATE gold_aa_internal.published_tours SET aa_name = $1"),
    Code("atoms", _SQL + r"acp_contract\.(?:tour_atoms|atom_segment\w*|route)\b", TEXT,
         "DELETE FROM acp_contract.tour_atoms WHERE tour_id = $1"),
    Code("places", _SQL + r"geo\.\w+", PLACES, "UPDATE geo.tour_place SET destination_id = $1"),
    Code("photos", _SQL + r"shared\.(?:place_photo|photo_folder_link|photo_place_review)\b", PHOTOS,
         "UPDATE shared.place_photo SET tour_id = $1"),
    Code("text", r"\bprocess_export\s*\(|\bimport\s+copy_repair_store\b|\bcopy_repair_store\.\w+\s*\(", TEXT,
         "await process_export(conn, version_id)"),
    *(Code(kind, _enqueues(kind), KIND_DATASETS[kind], f'await enqueue(pool, "{names[0]}", payload)')
      for kind, names in JOB_KINDS.items()),
)

# A script is about tours when a word of its file name is one of these (copy_repair_masters.py, photo_match.py) and it
# runs with a write switch in a CIS container or as a DB Migrate run-script. The kind follows the first word found.
NAME_WORDS = {
    "photo": "photos", "photos": "photos",
    "place": "places", "places": "places", "geocode": "places", "relocate": "places", "island": "places",
    "tour": "text", "tours": "text", "master": "text", "masters": "text", "itinerary": "text", "itineraries": "text",
    "regen": "text", "regenerate": "text", "rewrite": "text", "recompose": "text", "wave": "text", "waves": "text",
    "atom": "atoms", "atoms": "atoms", "atomize": "atoms", "reatomize": "atoms",
    "segment": "atoms", "segments": "atoms",
}

# A write switch: `APPLY=1` (also CREDIT_APPLY=1, PLACE_FIX_APPLY=1), `DRY_RUN=0`, `MODE=run`, `--apply`, the bare word.
WRITE_ARG = re.compile(r"(?:\w*_)?(?:APPLY|EXECUTE|COMMIT|WRITE)=(?:1|true|yes)|(?:\w*_)?DRY_?RUN=(?:0|false|no)|RUN=1|"
                       r"--(?:apply|run|execute|commit|write|live|go|no-dry-run)(?:=(?:1|true|yes))?|"
                       r"(?:\w*_)?(?:MODE|ACTION|STEP)=(?:run|apply|enqueue|send|submit|write|commit|execute|publish|"
                       r"repair|restore)|CONFIRM=yes|apply|run|commit|execute|write|enqueue|send|submit", re.I)
# The argument that names what a script with several modes does: `MODE=close`, `--mode=close`.
MODE_ARG = re.compile(r"(?:--)?(?:\w*_)?(?:MODE|ACTION|STEP)=(.*)", re.I | re.S)
# A script that reads its arguments or environment and knows such a switch does nothing without it. (One that reads
# neither only hands the switch to a script it starts.)
READS_INPUT = re.compile(r"\bargv\b|\bargparse\b|\benviron\b|\bgetenv\b|\bprocess\.env\b|\benv\.get\b")
HAS_SWITCH = re.compile(r"['\"`]--(?:apply|run|execute|commit|write|live|go|dry-run|no-dry-run)\b|['\"`](?:apply|run|"
                        r"commit|execute|enqueue|send|submit)['\"`]|"
                        r"['\"`](?:\w*_)?(?:APPLY|EXECUTE|COMMIT|WRITE|DRY_?RUN|MODE|ACTION|STEP)['\"`]|"
                        r"\benv\.(?:\w*_)?(?:APPLY|DRY_?RUN|MODE|ACTION|STEP)\b")
# Words that ask a script only to look: an argument of one without a switch, or the value of MODE=.
READ_ARG = re.compile(r"(?:--)?(?:dry|dry[-_]?run|plan|list|status|read|show|report|peek|check|preview|poll|jobs|help|"
                      r"detail|close|pick|before|after|count|verify|preflight|probe)", re.I)
