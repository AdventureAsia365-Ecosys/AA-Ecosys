# AA-1489: the UAT tools use the TEST- supplier codes

Refs AA-1489.

## Decisions

- The defaults name the test suppliers by their new codes (`TEST-000018`, `TEST-000019`: same digits). The patterns take
  both series; what a tool may touch is still decided by the SYNTHETIC name it reads from Booking, never by the code.
- The mail address of a test DMC stays `dmc-sup<digits>@`, so the addresses already saved remain right.

## Changed

- `tools/uat` (`b2b-e2e`, `b2b-fixture`, `owner-walks`) and their tests; the pilot rehearsal run book; the
  `supply.supplier.v1` contract page (`code`); ADR 0006a A10e (the code of a path).

## Tradeoffs

- An old command line with `SUP-000019` now names a real supplier. The name check refuses it.

## Should know

- Merge after the Booking migration bk-115 is applied on Dev: before that the default codes do not exist.
