#!/usr/bin/env python3
"""Cross-app contract check (AA-928). Needs jsonschema + PyYAML (tools/contracts/requirements.txt).

Checks every contract in docs/contracts/:

  JSON Schema event / view contracts (`<name>.v<major>[.<minor>].json`):
    J1  the file is a valid JSON Schema 2020-12 document;
    P1  the field policy of its major (`supply.hotel.v1` for `supply.hotel.v1.json` and `supply.hotel.v1.1.json`),
        as for HTTP contracts. A contract file added after the checker learnt JSON Schema contracts (AA-835) fails
        without a POLICY entry; the files that predate it are listed in JSON_PRE_CHECKER.

  HTTP contracts (`<name>.v<major>.openapi.yaml`, OpenAPI 3.1):
    O1  `openapi` is 3.1.x;
    O2  `info.title`, `info.version`, `info.x-aa-contract` (= the file name), `x-aa-producer`, `x-aa-consumers`;
    O3  every component schema is a valid JSON Schema 2020-12 schema;
    O4  every local `$ref` resolves;
    O5  operationIds are unique, every operation has responses, every `{param}` in a path is declared;
    O6  every security requirement names a declared scheme, and its scopes exist in that scheme;
    P1  the contract's field policy (POLICY below, from the CRM design): forbidden field names, PII markers
        (`x-pii`, keys starting `pii:`) and personal-data field names in contracts that must carry none.

  Samples (`docs/contracts/samples/<contract>/<case>.json`, see the folder README; <contract> is the HTTP contract
  name or the JSON Schema file name without `.json`):
    S1  the sample names an existing contract and, for an HTTP contract, a component schema (a JSON Schema contract
        sample has no `schema`: the payload is validated against the whole file);
    S2  `expect: valid` → the payload validates against the schema AND passes the field policy;
        `expect: invalid` → the schema or the policy rejects it;
    S3  a sample with `rule: <r>` must be rejected by that policy rule (proves the scan, independent of the schema);
    S4  every HTTP contract and every JSON Schema contract outside JSON_PRE_CHECKER has at least one valid sample,
        and the negative samples the design requires exist (REQUIRED_NEGATIVES).

  Registry:
    R1  docs/contracts/README.md names every contract file.
    R2  AA-1389: the workqueue registry (`rules/workqueue.registry.v1.json`, the closed key enum per app of
        workqueue.counts.v1) is well formed: every key matches the contract's key pattern, every band is a band of
        the contract, `counts_toward_total` is a boolean, the label is short plain text, the path is a path on the
        owning app's host (never a link to another host), the static query holds strings only and `due` is
        `overdue`, `dated` (each item carries its own deadline: late and due_today are integers) or `none`.

  App copies:
    M1  an app that vendors a contract or a rules file (`apps/<repo>/docs/contracts/<same file name>`, or
        `.../docs/contracts/rules/<same file name>`, e.g. AA-CIS-App's copy of
        catalog.http.v1 that its conformance test reads) holds a byte-identical copy. The app repos are separate
        checkouts under the workspace, so this runs where they are present (the workspace) and is skipped in this
        repo's CI, where apps/ is absent.

Usage:  python tools/contracts/check_contracts.py [--root <repo>]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = Path("docs/contracts")
OPENAPI_FILE = re.compile(r"^(?P<name>[a-z0-9_.-]+\.v\d+)\.openapi\.yaml$")
SCHEMA_FILE = re.compile(r"^[a-z0-9_.-]+\.v\d+(\.\d+)?\.json$")
MAJOR = re.compile(r"^(?P<major>[a-z0-9_.-]+?\.v\d+)(\.\d+)?$")
HTTP_METHODS = {"get", "put", "post", "delete", "patch", "head", "options", "trace"}

# Personal-data field names that a no-PII contract must not carry (heuristic on top of the x-pii / pii: markers).
PII_FIELD_NAMES = frozenset({
    "email", "email_address", "phone", "phone_number", "mobile", "display_name", "first_name", "last_name",
    "full_name", "given_name", "family_name", "dob", "date_of_birth", "birth_date", "birthday", "passport",
    "passport_number", "passport_no", "address", "street_address", "emergency_contact", "traveller_name",
    "traveler_name", "guest_name",
})
# Name endings that mark personal data whatever the prefix ("owner_email", "guest_phone").
PII_FIELD_SUFFIXES = ("_email", "_email_address", "_phone", "_phone_number")


@dataclass(frozen=True)
class Policy:
    """Field rules for one contract. Sources: design v3 §3.1, §4.8 (L1), §5.2 (Fix B19); AA-813 addendum (S238)."""

    forbidden_keys: frozenset[str] = frozenset()
    forbidden_patterns: tuple[str, ...] = ()
    no_pii: bool = True
    allowed_pii_classes: frozenset[str] = frozenset()
    # (component schema, property, x-pii class): the only personal-data fields a no-PII contract may carry. Each one
    # must be tagged with exactly that class and be writeOnly (sent once, never returned) — AA-941 first-owner invite.
    pii_write_only_fields: frozenset[tuple[str, str, str]] = frozenset()
    # Field names the personal-data name heuristic must not flag in this contract: business data that shares a name
    # with personal data (a hotel's street address). Forbidden keys and x-pii / pii: markers still apply.
    pii_name_exempt: frozenset[str] = frozenset()
    # (component schema, property): a forbidden field name this contract may still carry there, a reviewed exception
    # (booking.b2b.v1: the provider's name and confirmation number on a service document after AA confirms). In a
    # sample, the component is the sample's ``schema``.
    exempt_fields: frozenset[tuple[str, str]] = frozenset()
    why: str = ""

    def write_only_pii(self, schema: str | None, prop: str) -> str | None:
        """The x-pii class allowed for this write-only field, or None."""
        for s_name, p_name, cls in self.pii_write_only_fields:
            if s_name == schema and p_name == prop:
                return cls
        return None


_SUPPLY_POLICY = Policy(
    forbidden_keys=frozenset({"supplier", "supplier_id", "net_amount", "net_rate", "rate", "rates", "margin",
                              "internal_notes", "notes", "links", "url"}),
    forbidden_patterns=(r"^suppliers?(_|$)", r"(^|_)net(_|$)", r"^rates?(_|$)", r"(^|_)rates?$",
                        r"(^|_)margins?(_|$)", r"(^|_)notes?$", r"(^|_)links?$", r"(^|_)urls?(_|$)",
                        r"(^|_)(price|cost|commission)s?(_|$)"),
    pii_name_exempt=frozenset({"address"}),
    why="supply facts only: no supplier identity, rates, margins, notes or links, and photos by entity_media id, "
        "never a URL (ADR 0004a decision 3); a hotel's address is business data",
)

POLICY: dict[str, Policy] = {
    # L1 console: "a response test forbids trip, pipeline and revenue keys"; no PII (design v3 §4.8, AA-928 R case).
    "crm.ops.v1": Policy(
        forbidden_keys=frozenset({"trip_count", "revenue"}),
        forbidden_patterns=(r"^trips?(_|$)", r"(^|_)trips?_count$", r"(^|_)revenue(_|$)", r"^pipeline",
                            r"(^|_)margin(_|$)", r"(^|_)commission(_|$)", r"(^|_)gmv(_|$)", r"(^|_)bookings?_value"),
        # AA-941: the first-owner invite sends the owner's address once (vault-encrypted by the CRM, never returned).
        # AA-979: the CIS relay of a Content studio invitation sends the invited address once (sealed by the CRM).
        pii_write_only_fields=frozenset({("OwnerInviteRequest", "owner_email", "contact"),
                                         ("StudioInvitationRequest", "email", "contact")}),
        why="L1 console: no trip, pipeline, revenue, margin or commission figures and no personal data "
            "(two write-only fields: the first-owner invite and the studio invitation addresses)",
    ),
    # Fix B19: the agency price is b2b_price; the supplier net never leaves Booking. No PII crosses the API.
    # AA-1037 (1.5): the agency's own invoices never carry AA's staff note, a void / reject reason, a staff member
    # (``*_by``), a payment bank reference or document, the amount waiting for approval or the bill-to snapshot.
    # S305 (B2B data filter policy, root data standards): DMC to agency, never the supplier's name, code, contact,
    # notes or answer reference, nor AA's margin or markup; the one reviewed exception is a service document after AA
    # confirms (the voucher's confirmation number, the confirmation's supplier_confirmations). 1.22 (AA-1355, ADR 0024
    # decision 13): the voucher names the place of service only (its name and the place's ``address``, a hotel's, not a
    # person's), never the DMC, so ``supplier`` lost its exemption.
    "booking.b2b.v1": Policy(
        forbidden_keys=frozenset({"supplier_net", "staff_note", "void_reason", "reject_reason", "recorded_by",
                                  "approved_by", "rejected_by", "voided_by", "issued_by", "reference", "document_ref",
                                  "bill_to", "waiting", "supplier_name", "supplier_ref", "supplier_contact",
                                  "internal_notes", "margin"}),
        forbidden_patterns=(r"supplier_net", r"(^|_)net_cost(_|$)", r"(^|_)supplier_cost(_|$)",
                            r"(^|_)supplier_rate(_|$)", r"_by$", r"^bill_to",
                            r"^supplier(_(name|code|id|ref|reference|contact|email|phone|notes?|confirmations?))?$",
                            r"(^|_)margins?(_|$)", r"(^|_)markups?(_|$)", r"internal_notes?", r"(^|_)dmc(_|$)",
                            r"confirmation_ref"),
        exempt_fields=frozenset({("BookingVouchers", "confirmation_ref"), ("BookingVouchers", "address"),
                                 ("ConfirmationLine", "supplier_confirmations"),
                                 ("BookingConfirmation", "supplier_confirmations")}),
        why="b2b_price only; supplier net cost never leaves Booking; pax counts only; an agency invoice without staff "
            "notes, reasons, staff names, bank references, documents or the bill-to snapshot; no supplier identity, "
            "contact, notes, answer reference or AA margin (a voucher names its place of service and confirmation number)",
    ),
    # AA-682 S5 My Payments (S252 design §5, §8): the traveller's own payment requests. Never a staff member, payment
    # evidence, a bank reference or staff note, an internal note or reason, the bill-to snapshot, a net cost, a margin
    # or a supplier; no name, e-mail or phone. The only personal data are the traveller's own trip dates (pii:travel).
    "booking.customer.v1": Policy(
        forbidden_keys=frozenset({"recorded_by", "verified_by", "voided_by", "sent_by", "created_by", "updated_by",
                                  "staff", "evidence_url", "evidence_file_id", "net_amount", "supplier_net",
                                  "supplier_id", "supplier", "notes", "note", "internal_notes", "reference",
                                  "cancel_reason", "void_reason", "bill_to_name", "bill_to_email", "bill_to_address",
                                  "email", "phone", "name", "margin", "idempotency_key", "request_sha256"}),
        forbidden_patterns=(r"_by$", r"^staff", r"(^|_)evidence(_|$)", r"(^|_)net(_|$)", r"(^|_)suppliers?(_|$)",
                            r"(^|_)notes?$", r"(^|_)references?$", r"(^|_)reasons?$", r"^bill_to",
                            r"(^|_)e?mails?(_|$)", r"(^|_)phones?(_|$)", r"(^|_)names?$", r"(^|_)margins?(_|$)",
                            r"(^|_)costs?(_|$)", r"(^|_)idempotency"),
        no_pii=False,
        allowed_pii_classes=frozenset({"travel"}),
        why="the traveller's own payment requests: no staff, evidence, bank reference, note, reason, bill-to, net, "
            "margin, cost or supplier field and no name or contact; trip dates (pii:travel) only",
    ),
    # Content only: prices come from booking.b2b.v1.
    "catalog.http.v1": Policy(
        forbidden_keys=frozenset({"supplier_net", "b2b_price"}),
        forbidden_patterns=(r"supplier_net",),
        why="published content only, no prices, no personal data",
    ),
    # Membership only: (iss, sub) is pii:online_id; no email, no display name, no CRM role (AA-978 R case).
    "tenant.membership.v1": Policy(
        forbidden_keys=frozenset({"crm_role", "role", "email", "display_name", "phone"}),
        no_pii=False,
        allowed_pii_classes=frozenset({"online_id"}),
        why="identity (iss, sub) and Content studio role only; never a CRM role, email or name",
    ),
    # AA-1028 R1 (root ADR 0019 d2): account state, subscriptions and feature keys only. The bill-to fields, prices,
    # billing references and the writer's actor stay in CIS; no personal data crosses.
    "tenant.entitlements.v1": Policy(
        forbidden_keys=frozenset({"billing_email", "legal_entity_name", "tax_id", "billing_address", "billing_country",
                                  "billing_ref", "paid_through", "price_usd_monthly", "price_extra_seat_usd",
                                  "actor", "email", "updated_by", "granted_by", "reason"}),
        forbidden_patterns=(r"^billing", r"(^|_)prices?(_|$)", r"(^|_)tax(_|$)", r"_by$", r"^actor$",
                            r"(^|_)reasons?$(?<!suspend_reason)", r"paid_through"),
        why="account status, subscriptions and feature keys only: no bill-to field, price, billing reference, "
            "override reason or actor, and no personal data",
    ),
    # AA-1036 R3 (root ADR 0019 d7): an agency's add-ons and its requests, relayed by the CRM for its CRM owner. The
    # agency's own note and the reason staff wrote for it cross; the staff actor, the requester's name or e-mail, a
    # CRM role, the plan key, the attach job, a price and a billing field never do.
    # AA-1139 (1.1, the agency app's TripPlanner module): the planner's lead route carries `lead_email`, the mailbox the
    # agency itself chose to receive planner leads (business data, like a hotel's address; CIS refuses a non-public
    # domain). It is the only e-mail-named field exempt from the name heuristic; `email` and every other `*_email` stay
    # refused.
    "tenant.addons.v1": Policy(
        forbidden_keys=frozenset({"actor", "email", "display_name", "role", "crm_role", "requested_by", "decided_by",
                                  "plan_key", "provision_job_id", "job_id", "job_error"}),
        forbidden_patterns=(r"_by$", r"^actor$", r"^billing", r"(^|_)prices?(_|$)", r"(^|_)roles?$", r"(^|_)jobs?(_|$)"),
        pii_name_exempt=frozenset({"lead_email"}),
        why="add-on states and the agency's own requests only: no staff actor, requester name or e-mail, CRM role, "
            "plan key, attach job, price or billing field (the planner's lead mailbox is the agency's business inbox)",
    ),
    # AA-1093 (tenant offboarding erasure saga): requests and reports carry ids, counts, codes and hashes only. The
    # approver and every other actor stay in CIS; a row value, a before / after audit value, the tenant's name, slug or
    # trading name, a free-text reason or note and personal data never cross.
    "tenant.erasure.v1": Policy(
        forbidden_keys=frozenset({"approved_by", "actor", "name", "trading_name", "slug", "email", "reason", "note",
                                  "row_values", "values", "before", "after", "snapshot_id"}),
        forbidden_patterns=(r"_by$", r"^actor$", r"(^|_)names?$", r"^slug$", r"(^|_)notes?$", r"(^|_)reasons?$",
                            r"(^|_)values?$", r"^(before|after)$", r"(^|_)snapshot(_|$)"),
        why="erasure requests and reports: ids, counts, codes and hashes only; no actor or approver, row value, "
            "audit before / after value, tenant name or slug, free-text reason or note, snapshot id or personal data",
    ),
    # AA-1105 (root ADR 0022): the AA Academy learning API to the CRM web academy host. Quiz answers never leave the
    # server before a submission (the graded result names `correct_choices`, never an `answer` key); the learner's
    # display name is the only personal data (pii:name, shown on the verify view); no e-mail, identity subject,
    # verification-code hash or token crosses.
    "learn.http.v1": Policy(
        forbidden_keys=frozenset({"answer", "answers", "email", "iss", "sub", "code_sha256", "token", "access_token",
                                  "id_token", "refresh_token", "password", "admin_user_id"}),
        forbidden_patterns=(r"(^|_)answers?$", r"(^|_)e?mail(_|$)", r"sha256", r"(^|_)tokens?$", r"(^|_)password"),
        no_pii=False,
        allowed_pii_classes=frozenset({"name"}),
        why="learning progress, server-graded results and the certificate verify view; no correct answer before a "
            "submission, no e-mail, identity subject, code hash or token; the display name is the only personal data",
    ),
    # Signed cache purge notice (AA-987): served-state events only; no prices, no personal data.
    "catalog.tour.lifecycle.v1": Policy(
        forbidden_keys=frozenset({"supplier_net", "b2b_price", "price"}),
        forbidden_patterns=(r"supplier_net",),
        why="tour keys and served-state events only, no prices, no personal data",
    ),
    # ISO 3166-1 reference data (AA-851, CIS 279): codes and names only, no prices, no personal data.
    "catalog.country.v1": Policy(
        forbidden_keys=frozenset({"supplier_net", "b2b_price", "price"}),
        forbidden_patterns=(r"supplier_net", r"(^|_)prices?(_|$)"),
        why="ISO 3166-1 reference data and destination country keys only; no prices, no personal data",
    ),
    # AA-1094 (CIS 404, root ADR 0019 d10 / b5): an agency's own tour text for its TripPlanner pages. The agency is the
    # merchant of record, so no AA price of any kind; the T2 gate output (scores, QA state, judge verdict, generation
    # metadata, the admin FactSheet) stays admin-side (the CIS tenant projection rule); no personal data.
    "catalog.tenant_tour.v1": Policy(
        forbidden_keys=frozenset({"price", "from_price", "b2b_price", "supplier_net", "quality_score", "qa_status",
                                  "judge_breakdown", "generation_meta", "fs_id"}),
        forbidden_patterns=(r"(^|_)prices?(_|$)", r"supplier_net", r"(^|_)scores?(_|$)", r"^qa_", r"judge",
                            r"generation_meta"),
        why="an agency's own tour text and AA's facts of the live tour only; no price, no gate output, no personal "
            "data",
    ),
    # AA-1438 (CIS catalog.v_tour_supplier_v1): the AA supplier id CIS links to each live tour, for Booking's operating-DMC suggestion.
    # Identity only: the supplier's name, contact, rates, net prices and margins stay in Booking; no personal data.
    "catalog.tour_supplier.v1": Policy(
        forbidden_keys=frozenset({"supplier_name", "company_name", "contact", "net_amount", "price", "margin",
                                  "internal_notes"}),
        forbidden_patterns=(r"(^|_)names?$", r"(^|_)net(_|$)", r"(^|_)(price|cost|rate|commission)s?(_|$)",
                            r"(^|_)margins?(_|$)", r"(^|_)notes?$", r"(^|_)contacts?(_|$)"),
        why="the catalog key, the linked AA supplier id and its change time only; no supplier name, contact, rate, "
            "net price or margin, no personal data",
    ),
    # AA-1461 (CIS catalog.v_tour_place_browse_v1): the resolved places of each live tour for TripPlanner country browse.
    # A live catalog tour (needed from 1.4 on, AA-1480): AA's published text and photos, never a price (ADR 0005).
    "catalog.tour.v1": Policy(
        forbidden_keys=frozenset({"price", "price_raw", "from_price", "b2b_price", "supplier_net", "quality_score"}),
        forbidden_patterns=(r"(^|_)prices?(_|$)", r"supplier_net", r"(^|_)scores?(_|$)"),
        why="the published tour, its days, places and photos only; no price, no gate output, no personal data",
    ),
    # Place facts only: no price, no text of the tour, no personal data.
    "catalog.tour_place_browse.v1": Policy(
        forbidden_keys=frozenset({"price", "from_price", "b2b_price", "day_text", "itinerary_text", "body", "email"}),
        forbidden_patterns=(r"(^|_)prices?(_|$)", r"(^|_)text$", r"(^|_)body$", r"(^|_)emails?(_|$)"),
        why="the tour key, the day and the resolved destination with its coordinates only; no price, no tour text, no "
            "personal data",
    ),
    # ADR 0004a decision 3 (AA-835): supply facts only. Supplier identity, contracts, rates, margins and internal
    # notes never reach CIS; photos travel as entity_media ids, never a free URL (SSRF, unlicensed images).
    "supply.hotel.v1": _SUPPLY_POLICY,
    "supply.service.v1": _SUPPLY_POLICY,
    # TripPlanner hand-off (AA-908 v1.4): the contact the traveller gave and, when signed in, the verified identity
    # (iss, sub) read from the token. The token itself, a password or a one-time code never crosses.
    "inquiry.submitted.v1": Policy(
        forbidden_keys=frozenset({"access_token", "id_token", "refresh_token", "token", "password", "otp"}),
        forbidden_patterns=(r"(^|_)tokens?$", r"(^|_)password", r"(^|_)otp(_|$)"),
        no_pii=False,
        why="the traveller's contact and verified identity only; never a token, password or one-time code",
    ),
    # AA-1038 R5 slice 3 (root ADR 0019 d11): a traveller's trip request to ONE agency tenant. The contact the
    # traveller typed (pii:contact) and the trip wishes (pii:travel) cross; a guest session or token, an access token,
    # a password or one-time code, an IP address or user agent, and any price (an AA B2B price above all) never do.
    "lead.submitted.v1": Policy(
        forbidden_keys=frozenset({"access_token", "id_token", "refresh_token", "token", "guest_token", "password",
                                  "otp", "session_id", "ip", "ip_address", "user_agent", "b2b_price",
                                  "supplier_net", "net_amount", "price"}),
        forbidden_patterns=(r"(^|_)tokens?$", r"(^|_)password", r"(^|_)otp(_|$)", r"(^|_)sessions?(_|$)",
                            r"^ip(_|$)", r"(^|_)user_agent$", r"supplier_net", r"(^|_)prices?(_|$)",
                            r"(^|_)net_amount$"),
        no_pii=False,
        allowed_pii_classes=frozenset({"contact", "travel"}),
        why="the traveller's own contact and trip wishes for one agency; never a session, token, IP address, user "
            "agent or price",
    ),
    # AA-1389 (root ADR 0025 decision 6): cross-app open-item counts. Counts, codes and a check time only: never
    # money, a name or any personal data, an id (record, agency, tenant), a link, the oldest item's time, a filter or
    # free text, so a count cannot point at a person or a record.
    "workqueue.counts.v1": Policy(
        forbidden_keys=frozenset({"amount", "price", "total_usd", "name", "email", "id", "tenant", "agency", "url",
                                  "href", "oldest_at", "filter", "text", "title", "items", "earliest_due", "sub"}),
        forbidden_patterns=(r"(^|_)ids?$", r"(^|_)(amount|price|cost|usd|money|revenue|margin)s?(_|$)",
                            r"(^|_)names?$", r"e?mail", r"^(tenant|agency|customer|supplier|staff|user)",
                            r"(^|_)(url|href|link)s?$", r"(^|_)oldest(_|$)", r"(^|_)filters?$", r"(^|_)(text|title|note)s?$",
                            r"(^|_)items?$", r"earliest"),
        why="counts per registry key, bands, access codes and a check time only; no money, name, id, link, oldest "
            "time, filter, item or free text",
    ),
    # AA-1152 (S285 B2 option C): an agency's own "from" prices for its planner pages. The number the agency shows is
    # its own; AA's B2B price, the agency's markup, AA's RRP, a net, a margin and a supplier never cross.
    "tripplanner.agency_prices.v1": Policy(
        forbidden_keys=frozenset({"b2b_price", "b2b_price_per_person", "supplier_net", "net_amount", "markup_pct",
                                  "retail_markup_pct", "rrp_per_person", "margin", "supplier_id"}),
        forbidden_patterns=(r"(^|_)b2b(_|$)", r"supplier", r"(^|_)net(_|$)", r"markup", r"(^|_)rrp(_|$)",
                            r"margin"),
        why="the agency's own final price per traveller and its show-prices switch only; never AA's B2B price, the "
            "agency's markup, AA's RRP, a net, a margin or a supplier",
    ),
}

# The negative samples the design requires (AA-928 Done-when R case). rule = a forbidden key, or "pii:".
REQUIRED_NEGATIVES: dict[str, tuple[str, ...]] = {
    "crm.ops.v1": ("trip_count", "revenue", "pii:"),
    # AA-1037 (1.5): a staff note, the bill-to snapshot and a payment's approver on an agency invoice are each refused.
    # S305 (B2B data filter policy): a supplier's name, its answer reference, AA's margin and a supplier's internal notes.
    "booking.b2b.v1": ("supplier_net", "staff_note", "bill_to", "approved_by", "supplier_name", "supplier_ref", "margin",
                       "internal_notes"),
    # AA-682 S5: a staff name, an evidence URL, a net cost, a supplier and an internal note are each refused.
    "booking.customer.v1": ("recorded_by", "evidence_url", "net_amount", "supplier_id", "notes"),
    # AA-835 S1: a supplier net amount, the supplier id, internal notes and a free photo URL are each refused.
    "supply.hotel.v1": ("net_amount", "supplier_id", "internal_notes", "url"),
    "supply.service.v1": ("net_amount", "supplier_id", "internal_notes", "url"),
    # AA-1028: the bill-to e-mail, a plan price and the writer's actor are each refused.
    "tenant.entitlements.v1": ("billing_email", "price_usd_monthly", "actor"),
    # AA-1036 R3: the staff member who decided and the attach job are each refused.
    "tenant.addons.v1": ("decided_by", "provision_job_id"),
    # AA-1093: an erasure report never names the approver, never carries a row value or the tenant's trading name.
    "tenant.erasure.v1": ("approved_by", "row_values", "trading_name"),
    # AA-1105: a quiz attempt never carries an answer, the verify view never an e-mail or the code hash.
    "learn.http.v1": ("answer", "email", "code_sha256"),
    # AA-908: the hand-off never carries the traveller's token.
    "inquiry.submitted.v1.4": ("access_token",),
    # AA-1094: a tenant tour row never carries a price or a T2 score.
    "catalog.tenant_tour.v1": ("price", "quality_score"),
    # AA-1438: a tour-supplier row never carries the supplier's name or a net amount.
    "catalog.tour_supplier.v1": ("company_name", "net_amount"),
    # AA-1480: a catalog tour never carries a price.
    "catalog.tour.v1.4": ("price",),
    # AA-1461: a browse place row never carries a price or the tour's day text.
    "catalog.tour_place_browse.v1": ("price", "day_text"),
    # AA-1038: a lead never carries the guest session, an AA B2B price or a token.
    "lead.submitted.v1": ("session_id", "b2b_price", "access_token"),
    # AA-1389: counts never carry money, a name, a link, the oldest item's time or a record / agency id.
    "workqueue.counts.v1": ("amount", "name", "href", "oldest_at", "id"),
    # AA-1152: the agency's price list never carries AA's B2B price or the agency's markup.
    "tripplanner.agency_prices.v1": ("b2b_price_per_person", "markup_pct"),
}

# JSON Schema contract files that predate the JSON field policy (AA-835): no POLICY entry or sample is required
# for them. A new file, including a new minor of these families, needs both (its family may add the entry).
JSON_PRE_CHECKER: frozenset[str] = frozenset({
    "catalog.graph.v1", "catalog.graph.v1.1", "catalog.graph.v1.2",
    "catalog.tour.v1", "catalog.tour.v1.1", "catalog.tour.v1.2", "catalog.tour.v1.3",
    "inquiry.submitted.v1", "inquiry.submitted.v1.1", "inquiry.submitted.v1.2", "inquiry.submitted.v1.3",
})


def policy_name(contract: str) -> str:
    """The POLICY key of a contract: its major (`supply.hotel.v1.1` -> `supply.hotel.v1`)."""
    m = MAJOR.match(contract)
    return m.group("major") if m else contract


@dataclass
class Report:
    errors: list[tuple[str, str]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def error(self, path: str, msg: str) -> None:
        self.errors.append((path, msg))


def rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


# ---------------------------------------------------------------- field policy


def walk(node: Any, trail: str = "") -> Iterator[tuple[str, Any, Any]]:
    """Yield (trail, key, value) for every dict entry, depth first."""
    if isinstance(node, dict):
        for k, v in node.items():
            here = f"{trail}/{k}"
            yield here, k, v
            yield from walk(v, here)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{trail}/{i}")


def key_violation(policy: Policy, key: str) -> str | None:
    """The rule a field name breaks, or None. Returned value: the forbidden key, the pattern, 'pii:' or 'pii-name'."""
    low = key.lower()
    if low.startswith("pii:"):
        return "pii:"
    if low in policy.forbidden_keys:
        return low
    for pattern in policy.forbidden_patterns:
        if re.search(pattern, low):
            for fk in sorted(policy.forbidden_keys):  # report the design's key name when the pattern stands for it
                if re.search(pattern, fk):
                    return fk
            return pattern
    if policy.no_pii and low not in policy.pii_name_exempt and (low in PII_FIELD_NAMES
                                                                or low.endswith(PII_FIELD_SUFFIXES)):
        return "pii-name"
    return None


def scan_schema_doc(name: str, doc: dict, policy: Policy) -> list[str]:
    """Policy problems in a contract document: property names, required names and x-pii annotations."""
    problems: list[str] = []
    schemas = (doc.get("components") or {}).get("schemas") or {}

    def schema_of(trail: str) -> str | None:  # "/components/schemas/<S>/..." -> S
        parts = trail.split("/")
        return parts[3] if len(parts) > 3 and parts[1:3] == ["components", "schemas"] else None

    def allowed_field(trail: str, prop: str) -> str | None:
        cls = policy.write_only_pii(schema_of(trail), prop)
        if cls is None or trail != f"/components/schemas/{schema_of(trail)}/properties":
            return None
        return cls

    for trail, key, value in walk(doc):
        if key == "properties" and isinstance(value, dict):
            for prop in value:
                cls = allowed_field(trail, str(prop))
                if cls is not None:
                    spec = value[prop] if isinstance(value[prop], dict) else {}
                    if spec.get("x-pii") != cls or spec.get("writeOnly") is not True:
                        problems.append(f"{trail}/{prop}: {name} allows '{prop}' only as a writeOnly field tagged "
                                        f"x-pii '{cls}'")
                    continue
                if (schema_of(trail), str(prop)) in policy.exempt_fields:
                    continue
                rule = key_violation(policy, str(prop))
                if rule:
                    problems.append(f"{trail}/{prop}: field '{prop}' is not allowed in {name} ({rule}; {policy.why})")
        elif key == "required" and isinstance(value, list):
            for prop in value:
                if not isinstance(prop, str) or policy.write_only_pii(schema_of(trail), prop) is not None:
                    continue
                if (schema_of(trail), prop) in policy.exempt_fields:
                    continue
                if key_violation(policy, prop):
                    problems.append(f"{trail}: required field '{prop}' is not allowed in {name}")
        elif key == "x-pii":
            parts = trail.split("/")
            prop = parts[-2] if len(parts) >= 2 else ""
            if allowed_field("/".join(parts[:-2]), prop) == str(value):
                continue
            if policy.no_pii:
                problems.append(f"{trail}: {name} must carry no personal data, but a field is tagged x-pii '{value}'")
            elif str(value) not in policy.allowed_pii_classes:
                problems.append(f"{trail}: x-pii class '{value}' is not allowed in {name} (allowed: "
                                + ", ".join(sorted(policy.allowed_pii_classes)) + ")")
    return problems


def scan_payload(policy: Policy, payload: Any, schema: str | None = None) -> list[tuple[str, str]]:
    """(rule, message) for every policy breach in a sample payload (a top-level write-only PII field the policy allows
    for that schema is accepted)."""
    found: list[tuple[str, str]] = []
    for trail, key, value in walk(payload):
        if trail.count("/") == 1 and policy.write_only_pii(schema, str(key)) is not None:
            continue
        if (schema, str(key)) in policy.exempt_fields:
            continue
        rule = key_violation(policy, str(key))
        if rule:
            found.append((rule, f"{trail}: field '{key}' is forbidden ({rule})"))
        if isinstance(value, str) and value.lower().startswith("pii:"):
            found.append(("pii:", f"{trail}: value '{value[:40]}' is a pii: tag"))
    return found


# ---------------------------------------------------------------- OpenAPI structure


def resolve_pointer(doc: Any, pointer: str) -> Any:
    node = doc
    for part in pointer.lstrip("/").split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            raise KeyError(pointer)
    return node


def deref(doc: dict, node: Any) -> Any:
    seen = 0
    while isinstance(node, dict) and "$ref" in node and seen < 20:
        ref = node["$ref"]
        if not ref.startswith("#/"):
            return node
        node = resolve_pointer(doc, ref[1:])
        seen += 1
    return node


def check_openapi(path: Path, doc: Any, root: Path, report: Report) -> str | None:
    where = rel(path, root)
    m = OPENAPI_FILE.match(path.name)
    expected_name = m.group("name") if m else path.name
    if not isinstance(doc, dict):
        report.error(where, "not a YAML mapping")
        return None
    if not str(doc.get("openapi", "")).startswith("3.1."):
        report.error(where, f"O1 openapi must be 3.1.x, found {doc.get('openapi')!r}")
    info = doc.get("info") or {}
    for key in ("title", "version", "x-aa-contract", "x-aa-producer", "x-aa-consumers"):
        if not info.get(key):
            report.error(where, f"O2 info.{key} is missing")
    if info.get("x-aa-contract") and info["x-aa-contract"] != expected_name:
        report.error(where, f"O2 info.x-aa-contract is {info['x-aa-contract']!r}, the file name says {expected_name!r}")
    schemas = (doc.get("components") or {}).get("schemas") or {}
    for sname, schema in schemas.items():
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            report.error(where, f"O3 components.schemas.{sname} is not a valid 2020-12 schema: {exc.message}")
    for trail, key, value in walk(doc):
        if key == "$ref" and isinstance(value, str):
            if not value.startswith("#/"):
                report.error(where, f"O4 {trail}: only local $ref are allowed, found {value}")
                continue
            try:
                resolve_pointer(doc, value[1:])
            except KeyError:
                report.error(where, f"O4 {trail}: $ref {value} does not resolve")
    schemes = (doc.get("components") or {}).get("securitySchemes") or {}

    def check_security(reqs: Any, trail: str) -> None:
        for req in reqs or []:
            for scheme, scopes in (req or {}).items():
                if scheme not in schemes:
                    report.error(where, f"O6 {trail}: security scheme '{scheme}' is not declared")
                    continue
                declared: set[str] = set()
                for flow in ((schemes[scheme] or {}).get("flows") or {}).values():
                    declared |= set((flow or {}).get("scopes") or {})
                for scope in scopes or []:
                    if scope not in declared:
                        report.error(where, f"O6 {trail}: scope '{scope}' is not declared in '{scheme}'")

    check_security(doc.get("security"), "security")
    op_ids: dict[str, str] = {}
    for p, item in (doc.get("paths") or {}).items():
        item = item or {}
        path_params = {deref(doc, x).get("name") for x in item.get("parameters") or []
                       if isinstance(deref(doc, x), dict) and deref(doc, x).get("in") == "path"}
        for method, op in item.items():
            if method not in HTTP_METHODS:
                continue
            trail = f"paths.{p}.{method}"
            op = op or {}
            oid = op.get("operationId")
            if not oid:
                report.error(where, f"O5 {trail}: no operationId")
            elif oid in op_ids:
                report.error(where, f"O5 {trail}: operationId '{oid}' is also used by {op_ids[oid]}")
            else:
                op_ids[oid] = trail
            if not op.get("responses"):
                report.error(where, f"O5 {trail}: no responses")
            declared = set(path_params)
            for x in op.get("parameters") or []:
                x = deref(doc, x)
                if isinstance(x, dict) and x.get("in") == "path":
                    declared.add(x.get("name"))
            for needed in re.findall(r"{([^}]+)}", p):
                if needed not in declared:
                    report.error(where, f"O5 {trail}: path parameter '{needed}' is not declared")
            check_security(op.get("security"), trail)
    check_policy(where, expected_name, doc, report)
    return expected_name


def check_policy(where: str, name: str, doc: dict, report: Report, required: bool = True) -> None:
    """P1: the contract's field policy (by major) exists and its document breaks none of it."""
    policy = POLICY.get(policy_name(name))
    if policy is None:
        if required:
            report.error(where, f"P1 no field policy for {policy_name(name)}: add an entry to POLICY in "
                                "tools/contracts/check_contracts.py (reviewed code, not the contract file)")
        return
    for problem in scan_schema_doc(name, doc, policy):
        report.error(where, f"P1 {problem}")


# ---------------------------------------------------------------- samples


def validator_for(name: str, doc: dict, schema_name: str) -> Draft202012Validator:
    uri = f"urn:aa:contract:{name}"
    registry = Registry().with_resource(uri, Resource.from_contents(doc, default_specification=DRAFT202012))
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "$ref": f"{uri}#/components/schemas/{schema_name}"}
    return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())


def check_samples(samples_dir: Path, docs: dict[str, dict], root: Path, report: Report,
                  json_docs: dict[str, dict] | None = None) -> None:
    """Samples of HTTP contracts (`docs`, by contract name) and JSON Schema contracts (`json_docs`, by file stem)."""
    json_docs = json_docs or {}
    need_samples = set(docs) | {n for n in json_docs if n not in JSON_PRE_CHECKER}
    valid_count: dict[str, int] = {name: 0 for name in need_samples}
    negatives_seen: dict[str, set[str]] = {name: set() for name in set(docs) | set(json_docs)}
    if samples_dir.is_dir():
        files = sorted(p for p in samples_dir.rglob("*.json"))
    else:
        files = []
    for path in files:
        where = rel(path, root)
        try:
            sample = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            report.error(where, f"S1 not valid JSON: {exc}")
            continue
        name = sample.get("contract")
        if name != path.parent.name:
            report.error(where, f"S1 'contract' is {name!r} but the sample sits in {path.parent.name}/")
            continue
        schema_name = sample.get("schema")
        if name in json_docs:
            if schema_name is not None:
                report.error(where, f"S1 {name} is a JSON Schema contract: drop 'schema' (the whole file is the "
                                    "schema)")
                continue
            validator = Draft202012Validator(json_docs[name], format_checker=FormatChecker())
        elif name in docs:
            if schema_name not in ((docs[name].get("components") or {}).get("schemas") or {}):
                report.error(where, f"S1 {name} has no component schema {schema_name!r}")
                continue
            validator = validator_for(name, docs[name], schema_name)
        else:
            report.error(where, f"S1 no contract named {name}")
            continue
        expect = sample.get("expect")
        if expect not in ("valid", "invalid"):
            report.error(where, "S1 'expect' must be 'valid' or 'invalid'")
            continue
        payload = sample.get("payload")
        try:
            schema_errors = sorted(validator.iter_errors(payload), key=lambda e: [str(x) for x in e.absolute_path])
        except Exception as exc:  # noqa: BLE001 - a broken $ref (already reported as O4) must not crash the run
            report.error(where, f"S2 cannot validate against {schema_name}: {type(exc).__name__}: {str(exc)[:200]}")
            continue
        policy_hits = scan_payload(POLICY.get(policy_name(name), Policy()), payload, schema_name)
        if expect == "valid":
            for e in schema_errors:
                loc = "/".join(str(x) for x in e.absolute_path) or "(root)"
                report.error(where, f"S2 expected valid, schema error at {loc}: {e.message}")
            for _, msg in policy_hits:
                report.error(where, f"S2 expected valid, field policy: {msg}")
            if not schema_errors and not policy_hits:
                valid_count[name] = valid_count.get(name, 0) + 1
        else:
            if not schema_errors and not policy_hits:
                report.error(where, "S2 expected invalid, but both the schema and the field policy accept it")
            rule = sample.get("rule")
            if rule:
                if rule not in {r for r, _ in policy_hits}:
                    report.error(where, f"S3 the field policy does not flag rule '{rule}' (found: "
                                 + (", ".join(sorted({r for r, _ in policy_hits})) or "nothing") + ")")
                else:
                    negatives_seen[name].add(rule)
                    report.notes.append(f"{where}: rejected by field policy '{rule}'"
                                        + (f" and by the schema ({len(schema_errors)} errors)" if schema_errors
                                           else " (the schema alone would accept it)"))
    for name, count in valid_count.items():
        if count == 0:
            report.error(f"{CONTRACTS.as_posix()}/samples/{name}/", f"S4 {name} has no valid sample")
    for name, rules in REQUIRED_NEGATIVES.items():
        for rule in rules:
            if (name in docs or name in json_docs) and rule not in negatives_seen.get(name, set()):
                report.error(f"{CONTRACTS.as_posix()}/samples/{name}/",
                             f"S4 the design requires a rejected {name} sample with rule '{rule}'")


# ---------------------------------------------------------------- main


def check_app_copies(root: Path, report: Report) -> None:
    """M1: every app copy of a contract file equals the root file byte for byte."""
    compared = 0
    sources = [*sorted((root / CONTRACTS).glob("*")), *sorted((root / CONTRACTS / "rules").glob("*"))]
    for path in sources:
        if path.suffix not in (".json", ".yaml") or not path.is_file():
            continue
        sub = path.parent.relative_to(root).as_posix()
        for copy in sorted((root / "apps").glob(f"*/{sub}/{path.name}")):
            compared += 1
            if copy.read_bytes() != path.read_bytes():
                report.error(rel(copy, root), f"M1 differs from the root {rel(path, root)}: copy the root file "
                                              "into the app (change the root first)")
    if compared:
        report.notes.append(f"M1 {compared} app contract copies compared")


WORKQUEUE_REGISTRY = "workqueue.registry.v1.json"
WORKQUEUE_APPS = ("cis", "booking", "partner")
WORKQUEUE_KEY = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
WORKQUEUE_ITEM_KEYS = {"band", "counts_toward_total", "label", "path", "query", "due"}
# overdue: every item counted is late; dated: each item carries its own deadline (late and due_today are integers,
# AA-1368 CIS review_assigned_to_me); none: no due-date concept (late and due_today null)
WORKQUEUE_DUE = ("overdue", "dated", "none")


def check_workqueue_registry(root: Path, docs: dict[str, dict], report: Report) -> None:
    """R2 (AA-1389): the closed key enum per app of workqueue.counts.v1 is well formed."""
    path = root / CONTRACTS / "rules" / WORKQUEUE_REGISTRY
    contract = docs.get("workqueue.counts.v1")
    if contract is None:
        if path.exists():
            report.error(rel(path, root), "R2 the registry has no contract workqueue.counts.v1")
        return
    where = rel(path, root)
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(where, f"R2 the registry is missing or not JSON: {exc}")
        return
    schemas = (contract.get("components") or {}).get("schemas") or {}
    bands = set(((schemas.get("QueueCount") or {}).get("properties") or {}).get("band", {}).get("enum") or ())
    if set(doc.get("bands") or ()) != bands:
        report.error(where, f"R2 bands {doc.get('bands')} differ from the contract's {sorted(bands)}")
    apps = doc.get("apps") or {}
    if sorted(apps) != sorted(WORKQUEUE_APPS):
        report.error(where, f"R2 apps must be exactly {list(WORKQUEUE_APPS)}")
    count = 0
    for app, entry in apps.items():
        for key, item in ((entry or {}).get("queues") or {}).items():
            count += 1
            trail = f"{app}.{key}"
            if not WORKQUEUE_KEY.match(key):
                report.error(where, f"R2 {trail}: key does not match {WORKQUEUE_KEY.pattern}")
            if not isinstance(item, dict) or set(item) != WORKQUEUE_ITEM_KEYS:
                report.error(where, f"R2 {trail}: fields must be exactly {sorted(WORKQUEUE_ITEM_KEYS)}")
                continue
            if item["band"] not in bands:
                report.error(where, f"R2 {trail}: band {item['band']!r} is not a contract band")
            if not isinstance(item["counts_toward_total"], bool):
                report.error(where, f"R2 {trail}: counts_toward_total must be a boolean")
            label = item["label"]
            if not isinstance(label, str) or not 1 <= len(label) <= 60 or "<" in label:
                report.error(where, f"R2 {trail}: label must be plain text of 1-60 characters")
            route = item["path"]
            if not isinstance(route, str) or not route.startswith("/") or route.startswith("//") or "://" in route \
                    or "?" in route:
                report.error(where, f"R2 {trail}: path must be a path on the owning app's host, without a query")
            query = item["query"]
            if not isinstance(query, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                      for k, v in query.items()):
                report.error(where, f"R2 {trail}: query must map strings to strings")
            if item["due"] not in WORKQUEUE_DUE:
                report.error(where, f"R2 {trail}: due must be one of {', '.join(WORKQUEUE_DUE)}")
    report.notes.append(f"R2 workqueue registry: {count} keys")


def run(root: Path) -> Report:
    report = Report()
    contracts = root / CONTRACTS
    readme = (contracts / "README.md").read_text(encoding="utf-8") if (contracts / "README.md").exists() else ""
    json_docs: dict[str, dict] = {}
    for path in sorted(contracts.glob("*.json")):
        if not SCHEMA_FILE.match(path.name):
            report.error(rel(path, root), "J1 file name must be <name>.v<major>[.<minor>].json")
            continue
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
        except (json.JSONDecodeError, SchemaError) as exc:
            report.error(rel(path, root), f"J1 not a valid JSON Schema 2020-12 document: {exc}")
        else:
            json_docs[path.stem] = schema
            check_policy(rel(path, root), path.stem, schema, report, required=path.stem not in JSON_PRE_CHECKER)
        if path.name not in readme:
            report.error(rel(path, root), "R1 not listed in docs/contracts/README.md")
    docs: dict[str, dict] = {}
    for path in sorted(contracts.glob("*.yaml")):
        if not OPENAPI_FILE.match(path.name):
            report.error(rel(path, root), "O2 file name must be <name>.v<major>.openapi.yaml")
            continue
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            report.error(rel(path, root), f"O1 not valid YAML: {exc}")
            continue
        name = check_openapi(path, doc, root, report)
        if name:
            docs[name] = doc
        if path.name not in readme:
            report.error(rel(path, root), "R1 not listed in docs/contracts/README.md")
    check_samples(contracts / "samples", docs, root, report, json_docs)
    check_workqueue_registry(root, docs, report)
    check_app_copies(root, report)
    report.notes.insert(0, f"{len(list(contracts.glob('*.json')))} JSON Schema contracts, {len(docs)} HTTP contracts")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    args = parser.parse_args(argv)
    report = run(args.root.resolve())
    for note in report.notes:
        print(f"  {note}")
    for where, msg in report.errors:
        print(f"::error file={where},title=contracts::{msg}")
    print(f"contracts: {len(report.errors)} errors")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
