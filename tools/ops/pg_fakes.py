"""Shared by the tests of the tools/ops DB scripts (AA-1425, S313 lesson 241): asyncpg's own rule that the number of
arguments equals the number of $n placeholders, for a fake connection or pool (S297: a parameter sent to a query with
no $1 raised InterfaceError on the real server, and no fake had noticed)."""
from __future__ import annotations

import re


class InterfaceMismatch(Exception):
    """Stands in for asyncpg.InterfaceError (which carries no sqlstate)."""


class Denied(Exception):
    sqlstate = "42501"  # insufficient_privilege


def check_args(sql: str, args: tuple) -> None:
    wanted = len(set(re.findall(r"\$(\d+)", sql)))
    if len(args) != wanted:
        raise InterfaceMismatch(f"the server expects {wanted} argument(s), {len(args)} were passed")
