#!/usr/bin/env python3
"""Decision of artifact-publish-guard.sh (AA-1425 C, S313): a published page never calls confirm / alert / prompt.

The artifact frame blocks the browser's own dialogs, so a button guarded by `confirm(...)` does nothing when the tech
lead taps it (S275: "approve all" on a decision page did not work). Use a two-step button inside the page instead.

Reads the PreToolUse hook input (JSON) on stdin. Exit 0: publish. Exit 2: refused, the reason on stderr. It looks at
  - `publish_version`: content;
  - `edit_version`: every edits[].new_text;
  - `publish_files`: each file named in files[] whose served name is a page or a script, read from disk;
  - the built-in Artifact tool: file_path and the files it names, read from disk the same way.
Only code counts: <script> bodies, on<event>="..." attributes and script files. An edit fragment is code when every tag
in it stands inside a quoted string (`el.innerHTML = '<b>hi</b>'`); a fragment of markup counts up to a </script> it
does not open, and where its text holds an unmistakable call (`if (confirm(`, `window.alert('x'`) outside <code> / <pre>.
Prose that mentions confirm() passes, as do a method call (`dialog.prompt(`) and a call to a function the page defines
itself under that name. A file that cannot be read passes: the publish tool reports it. Any error passes: this hook
saves a broken button, it protects nothing.

Whether the page works on a phone stays a judgement. Test: python3 .claude/hooks/test_artifact_publish_guard.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

TOOL = re.compile(r"mcp__claude-artifacts__(publish_version|edit_version|publish_files)|(Artifact)")
PAGE = (".html", ".htm", ".svg")
SCRIPT = (".js", ".mjs", ".cjs")
MAX_FILE_BYTES = 33_554_432  # the publish tool's own limit for one file

_SCRIPT_BODY = re.compile(r"<script\b[^>]*>(.*?)(?:</script\b[^>]*>|\Z)", re.S | re.I)
_HANDLER = re.compile(r"(?:^|\s)on[a-z]+\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", re.I)
# A JavaScript string; a quote right after a letter is an apostrophe (don't), not the start of one.
_STRING = re.compile(r"`(?:\\.|[^`\\])*`|(?<!\w)'(?:\\.|[^'\\\n])*'|(?<!\w)\"(?:\\.|[^\"\\\n])*\"", re.S)
# A real tag, with the strings emptied first: `i<n && j>0` is a comparison.
_TAG = re.compile(r"<!(?:--|doctype)|</?[a-z][\w-]*(?:\s+[\w:@.-]+(?:\s*=\s*(?:\"\"|[^\s>\"'=]+))?)*\s*/?>", re.I)
_SCRIPT_TAIL = re.compile(r"\A((?:(?!<script\b).)*?)</script\b[^>]*>", re.S | re.I)
_SHOWN_CODE = re.compile(r"<(code|pre)\b[^>]*>.*?</\1\s*>", re.S | re.I)
_CALL_IN_TEXT = re.compile(r"\b(?:if|while)\s*\(\s*!?\s*(?:(?:window|self|globalThis)\s*\.\s*)?(?:confirm|alert|prompt)\("
                           r"|\b(?:window|self|globalThis)\.(?:confirm|alert|prompt)\(\s*['\"`\w]")
_DIALOG = re.compile(r"(?:^|[^.\w$])(?:(?:window|self|globalThis)\s*\.\s*)?(confirm|alert|prompt)\s*\(")
_COMMENT = re.compile(r"/\*.*?\*/|(?m:^\s*//[^\n]*$)", re.S)
# A name the page defines itself: `function confirm(`, `const prompt =`, a method `confirm() {`.
_OWN = r"(?:\bfunction\s+{n}\b|\b(?:const|let|var)\s+{n}\b|(?:^|[\s,{{]){n}\s*\([^()]*\)\s*\{{)"


def code_of(text: str, kind: str) -> str:
    """The script parts of a page ('page'), a script file ('script') or an edit fragment ('fragment')."""
    if kind == "script" or (kind == "fragment" and not _TAG.search(_STRING.sub('""', text))):
        return text
    parts = _SCRIPT_BODY.findall(text) + [a or b for a, b in _HANDLER.findall(text)]
    if kind == "fragment":
        parts += _SCRIPT_TAIL.findall(text) + _CALL_IN_TEXT.findall(_SHOWN_CODE.sub(" ", text))
    return "\n".join(parts)


def dialog_call(text: str, kind: str) -> str | None:
    code = _COMMENT.sub(" ", code_of(text, kind))
    for m in _DIALOG.finditer(code):
        name = m.group(1)
        native = re.search(r"(?:window|self|globalThis)\s*\.\s*\w+\s*\($", m.group(0))
        if native or not re.search(_OWN.format(n=name), code):
            return name
    return None


def check(data: dict) -> str | None:
    """None when the page may be published, else the refusal message."""
    m = TOOL.fullmatch(str(data.get("tool_name") or ""))
    ti = data.get("tool_input")
    if not m or not isinstance(ti, dict):
        return None
    texts: list[tuple[str, str, str]] = []  # (where, text, kind)
    if m.group(1) == "publish_version":
        texts.append(("content", str(ti.get("content") or ""), "page"))
    elif m.group(1) == "edit_version":
        for i, e in enumerate(ti.get("edits") or []):
            if isinstance(e, dict):
                texts.append((f"edits[{i}].new_text", str(e.get("new_text") or ""), "fragment"))
    else:
        named = ti.get("files") or []
        named = list(named.values()) if isinstance(named, dict) else named if isinstance(named, list) else []
        for f in [ti.get("file_path"), *named]:
            f = {"path": f} if isinstance(f, str) else f
            if not isinstance(f, dict) or not (f.get("path") or f.get("file_path")):
                continue
            f = {"as": f.get("as"), "path": f.get("path") or f["file_path"]}
            served = str(f["as"] or f["path"]).lower()
            kind = "page" if served.endswith(PAGE) else "script" if served.endswith(SCRIPT) else None
            if kind is None:
                continue
            p = Path(os.path.join(str(data.get("cwd") or "."), os.path.expanduser(str(f["path"]))))
            try:
                if p.stat().st_size <= MAX_FILE_BYTES:
                    texts.append((str(f["path"]), p.read_text(encoding="utf-8", errors="replace"), kind))
            except OSError:
                continue
    for where, text, kind in texts:
        name = dialog_call(text, kind)
        if name:
            return (f"BLOCKED by artifact_publish_guard: {where} calls {name}(), a browser dialog the artifact frame "
                    f"blocks, so the button behind it does nothing (S275). Confirm inside the page instead: the first "
                    f"tap changes the button to \"Tap again to confirm\", the second tap does it. Nothing was "
                    f"published.")
    return None


def main() -> int:
    try:
        msg = check(json.loads(sys.stdin.read()))
    except Exception as e:  # noqa: BLE001 - never block a publish on a hook bug; CI runs the tests
        print(f"artifact_publish_guard: {type(e).__name__}: {e} (publish allowed)", file=sys.stderr)
        return 0
    if msg:
        print(msg, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
