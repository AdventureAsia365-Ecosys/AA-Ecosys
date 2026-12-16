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

# The close of a rerun wave: not a change, the step that the hook holds while a check is owed.
WAVE_CLOSE = rf"/waves/(?:{ID}|['\"`]\s*\+[^\n]{{0,60}}?['\"`])/close\b"


class Code(NamedTuple):
    """Text in a script that writes tours without a staff route: SQL or a call of an app service."""

    kind: str
    pattern: str
    datasets: tuple[str, ...]
    example: str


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
KIND_DATASETS = {"text": TEXT, "atoms": TEXT, "places": PLACES, "photos": PHOTOS}

# A write switch: `APPLY=1` (also CREDIT_APPLY=1, PLACE_FIX_APPLY=1), `DRY_RUN=0`, `--apply`, `--run`, the bare word.
WRITE_ARG = re.compile(r"(?:\w*_)?(?:APPLY|EXECUTE|COMMIT|WRITE)=(?:1|true|yes)|(?:\w*_)?DRY_?RUN=(?:0|false|no)|RUN=1|"
                       r"--(?:apply|run|execute|commit|write|live|go|no-dry-run)(?:=(?:1|true|yes))?|"
                       r"apply|run|commit|execute|write", re.I)
# A script that reads its arguments or environment and knows such a switch does nothing without it. (One that reads
# neither only hands the switch to a script it starts.)
READS_INPUT = re.compile(r"\bargv\b|\bargparse\b|\benviron\b|\bgetenv\b|\bprocess\.env\b|\benv\.get\b")
HAS_SWITCH = re.compile(r"['\"`]--(?:apply|run|execute|commit|write|live|go|dry-run|no-dry-run)\b|['\"`](?:apply|run|"
                        r"commit|execute)['\"`]|['\"`](?:\w*_)?(?:APPLY|EXECUTE|COMMIT|WRITE|DRY_?RUN)['\"`]|"
                        r"\benv\.(?:\w*_)?(?:APPLY|DRY_?RUN)\b")
# Words that ask a script without a switch only to look.
READ_ARG = re.compile(r"(?:--)?(?:dry|dry-?run|plan|list|status|read|show|report|peek|check|preview|poll|jobs|help|"
                      r"detail|close)", re.I)
