"""Reading of script and request text for tour_change_guard.py (AA-1428): no state, no file access.

writes()    does a call of a route that has a dry run really write? Read from the body of the call, literal or held in a
            name. What cannot be read counts as a write; a switch that is not there has the default of the route.
branch_of() the text that one mode word of a script runs (`node load.cjs decide <id>`), for a script whose write switch
            belongs to another mode. "" when the switch guards that branch, or the word is none of its modes.
"""

from __future__ import annotations

import re
from functools import lru_cache

from tour_change_patterns import CONFIRM, HAS_SWITCH, Switch

SPAN = 6000  # how far a call, a statement or a block is read
DEPTH = 3  # names held in names, functions called by functions
WRITE, DRY, UNKNOWN = "write", "dry", "?"
FILE_READ = re.compile(r"\breadFile\w*\s*\(|\bjson\.load\s*\(|\bread_text\s*\(|\bopen\s*\(|\brequire\s*\(")
CURL = re.compile(r"\b(?:curl|wget)\b(?:'[^']*'|\"(?:\\[\s\S]|[^\"\\])*\"|\\[\s\S]|[^\n|;&\\'\"])*")
# The body of a curl call that stands somewhere else: -d "$BODY", -d @file, -d "$(cat file)", --data-binary @-
CURL_REF = re.compile(r"(?<!\S)(?:-d|--data[\w-]*|--json|--post-data)[\s=]*['\"]?(@-|@|\$\{?\w+|\$\()|(--post-file)")
CURL_FILE = re.compile(r"(?:@|--post-file[= ]|\$\(\s*(?:cat\s|<))\s*['\"]?([\w.~/-]+)")


def _until(code: str, at: int, stops: str, limit: int = SPAN) -> tuple[int, str]:
    """(position, character) of the first of `stops` outside brackets, or of the bracket that closes around `at`."""
    depth = 0
    for m in re.compile(rf"[()\[\]{{}}{stops}]").finditer(code, at, at + limit):
        c = m.group()
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                return m.start(), c
            depth -= 1
        elif depth == 0:
            return m.start(), c
    return min(at + limit, len(code)), ""


# --- does a call write? -------------------------------------------------------------------------------------------


def values(text: str, sw: Switch, whole: str) -> list[str]:
    """What each place of `text` that sets the switch says: WRITE, DRY or UNKNOWN. A name is looked up in `whole`."""
    out = []
    key = re.compile(rf"(?:(?<![\w.$-]){sw.key}\\?['\"]?\s*:|(?<![\w$-]){sw.key}\\?['\"]?\]?\s*=(?![=>]))\s*"
                     r"(?:bool(?:ean)?\s*=\s*)?")
    end = r"(?!\w)(?!\s*(?:[&|?=!<>+]|and\b|or\b|if\b))"
    for m in key.finditer(text):
        rest = text[m.end():m.end() + 160]
        if re.match(sw.write + end, rest):
            confirmed = not sw.confirmed or not re.match(sw.confirmed + end, rest)
            if not confirmed:  # a hide is a report until the body confirms it
                confirmed = any(v != DRY for v in values(text, CONFIRM, whole))
            out.append(WRITE if confirmed else DRY)
        elif re.match(sw.dry + end, rest):
            out.append(DRY)
        elif name := re.match(r"([A-Za-z_]\w*)\s*(?=[,;)}\]\n]|$)", rest):
            out += _named_values(name.group(1), sw, whole)
        elif not sw.named_values or re.match(r"[A-Za-z_$`(!]|\\?['\"]?\$", rest):  # `mode: 'cors'` is another option
            out.append(UNKNOWN)
    if re.search(rf"[{{,]\s*{sw.key}\s*[,}}]", text):  # { dry_run }
        out += _named_values(sw.key, sw, whole)
    return out


def _named_values(name: str, sw: Switch, whole: str) -> list[str]:
    """The values a name is given, when all are literal."""
    given = re.findall(rf"(?<![\w.$-]){re.escape(name)}\s*=(?![=>])\s*([^;\n]*)", whole)
    read = [WRITE if re.fullmatch(sw.write + r"\W*", g) else DRY if re.fullmatch(sw.dry + r"\W*", g) else UNKNOWN
            for g in given]
    return read if read and UNKNOWN not in read else [UNKNOWN]


BODY_NAMES = re.compile(r"(?:\b(?:body|json|data)\\?['\"]?\s*[:=]\s*(?:[\w.]+\(\s*)*|\.\.\.|\*\*)"
                        r"([A-Za-z_]\w*)\s*(?=[,)}\]\n]|$)|,\s*([A-Za-z_]\w*)\s*$|[{,]\s*(body|json|data)\s*(?=[,}])")


def _assigned(name: str, whole: str) -> str:
    """The statements that give `name`, or a key of it, a value."""
    out = []
    given = rf"(?<![\w.$-]){re.escape(name)}(?:\.\w+|\[[^\]\n]+\])?\s*(?::\s*[\w\[\], .|]+)?=(?![=>])"
    for m in re.finditer(given, whole):
        out.append(whole[m.start():_until(whole, m.end(), r"\n;")[0]])
    return "\n".join(out)


def _call_values(code: str, at: int, sw: Switch, whole: str, has_flag: bool) -> list[str]:
    """What the call around `at` (where its route stands) says about the switch."""
    end, closer = _until(code, at, "")
    for _ in range(DEPTH):  # post(url('/x'), body): the call is one bracket further out
        if closer != ")" or values(code[at:end], sw, whole) or BODY_NAMES.search(code[at:end]):
            break
        further, then = _until(code, end + 1, r"\n;")
        if then != ")":
            break
        end, closer = further, then
    text = code[at:end]
    seen: set[str] = set()
    absent = UNKNOWN if sw.dry_default and has_flag else DRY if sw.dry_default else WRITE
    for _ in range(DEPTH):
        if found := values(text, sw, whole):
            return found
        names = {next(x for x in m.groups() if x) for m in BODY_NAMES.finditer(text)} - seen
        if not names:
            if closer == ")" and not (seen and sw.dry_default and FILE_READ.search(text)):
                return [DRY if sw.dry_default else WRITE]
            if closer == ")":
                return [UNKNOWN]  # the body comes from a file
            break
        seen |= names
        text = "\n".join(filter(None, (_assigned(n, whole) for n in names)))
        if not text:
            break
    # a route in a table of calls, or a body that a function was given: what the whole script says
    everywhere = values(whole, sw, whole)
    if sw.dry_default:
        return everywhere or [absent]
    return [DRY] if everywhere and all(v == DRY for v in everywhere) else [WRITE]


def writes(code: str, path: str, sw: Switch, whole: str, has_flag: bool) -> bool:
    """A script that calls the route `path` writes at least once."""
    spots = [m.end() for m in re.finditer(rf"['\"`][^'\"`\s]*?(?={path})", code)]
    if spots:
        return any(v != DRY for at in spots for v in _call_values(code, at, sw, whole, has_flag))
    found = values(whole, sw, whole)  # a command line held in a string
    return any(v != DRY for v in found) if found else (has_flag or not sw.dry_default)


def curl_writes(code: str, path: str, sw: Switch, whole: str, files: str) -> bool:
    """One of the curl commands of `code` that name the route `path` writes. `whole`: the full command text; `files`:
    the text of the files a body comes from."""
    for m in CURL.finditer(code):
        if not re.search(path, m.group()):
            continue
        found = values(m.group(), sw, whole)
        ref = CURL_REF.search(m.group())
        if not found and ref:
            where = ref.group(1) or ""
            around = CURL.sub(" ", whole)
            found = values(f"{around}\n{files}", sw, whole)
            seen = "<<" in whole if where == "@-" else files if where in ("@", "$(", "") else re.search(
                rf"\b{where.strip('${')}=", around)
            found = found or ([] if seen else [UNKNOWN])
        if any(v != DRY for v in found or [DRY if sw.dry_default else WRITE]):
            return True
    return False


# --- the branch of one mode word ----------------------------------------------------------------------------------

_Q = "['\"`]"
# a switch read through a parser: args.apply, opts.run
PARSED = re.compile(r"\.(?:apply|run|execute|commit|write|live|go)\b(?!\s*[(=])")
STOPS = re.compile(r"\b(?:return|exit|quit|throw|raise)\b")


def _indented(code: str, line_start: int, body: int) -> int:
    """The end of the python block whose header starts at `line_start` and whose body starts at `body`."""
    indent = len(code[line_start:]) - len(code[line_start:].lstrip(" \t"))
    end = body
    for line in code[body:body + SPAN].splitlines(keepends=True):
        if line.strip() and len(line) - len(line.lstrip(" \t")) <= indent:
            break
        end += len(line)
    return end


def _block(code: str, at: int, python: bool) -> int:
    """The end of the statement or block that the condition around `at` guards."""
    if python:
        colon, _ = _until(code, at, r":")
        start = code.rfind("\n", 0, at) + 1
        line_end = code.find("\n", colon)
        if line_end < 0 or code[colon + 1:line_end].strip():
            return len(code) if line_end < 0 else line_end
        return _indented(code, start, line_end + 1)
    end, closer = _until(code, at, r"\n;")
    if closer == ")":
        body = re.compile(r"\s*").match(code, end + 1).end()
        if code[body:body + 1] == "{":
            return _until(code, body + 1, "")[0]
        return _until(code, body, r";\n")[0]
    return end


def _case(code: str, at: int) -> int:
    """The end of a `case` whose colon is before `at`: to the next case that is not just another name of this one."""
    while m := re.compile(r"\s*case\s+[^:\n]+:").match(code, at):
        at = m.end()
    depth = 0
    for m in re.compile(r"[(\[{]|[)\]}]|(?<![\w.])(?:case\b|default\s*:)").finditer(code, at, at + SPAN):
        if m.group() in "([{":
            depth += 1
        elif m.group() in ")]}":
            depth -= 1
        if depth < 0 or (depth == 0 and m.group()[0] in "cd"):
            return m.start()
    return min(at + SPAN, len(code))


def _branches(code: str, python: bool) -> list[tuple[str, int, int, str]]:
    """(word, start, end, condition without the word's own comparison) of each branch on a literal word."""
    out = []
    for m in re.finditer(rf"([\w$.\[\]]+)\s*(?<![!<>=])===?\s*{_Q}([\w-]+){_Q}|\bcase\s+{_Q}([\w-]+){_Q}\s*:|"
                         rf"([\w$.\[\]]+)\s+in\s*[\[({{]([^\n\])}}]*)[\])}}]|"
                         r"\[([^\n\]]*)\]\.includes\(\s*([\w$.]+)\s*\)", code):
        if m.group(3):
            end = _case(code, m.end())
            out.append((m.group(3), m.end(), end, code[m.end():end]))
            continue
        line = code.rfind("\n", 0, m.start()) + 1
        ifs = [x.start() for x in re.finditer(r"\b(?:if|elif)\b", code[line:m.start()])]
        start = line + ifs[-1] if ifs else m.start()
        words = [m.group(2)] if m.group(2) else re.findall(rf"{_Q}([\w-]+){_Q}", m.group(5) or m.group(6) or "")
        end = _block(code, m.end(), python)
        out += [(w, start, end, code[start:m.start()] + " " + code[m.end():end]) for w in words]
    return out


def _functions(code: str, python: bool) -> dict[str, tuple[int, int]]:
    """Name -> span of each function (and of each entry of a table of modes) the script defines."""
    out: dict[str, tuple[int, int]] = {}
    if python:
        for m in re.finditer(r"^[ \t]*(?:async\s+)?def\s+(\w+)\s*\(", code, re.M):
            out.setdefault(m.group(1), (m.start(), _block(code, _until(code, m.end(), "")[0] + 1, True)))
        for m in re.finditer(rf"{_Q}([\w-]+){_Q}\s*:\s*(?=[A-Za-z_]\w*\s*[,}}])", code):
            out.setdefault(m.group(1), (m.end(), _until(code, m.end(), ",")[0]))
        return out
    for m in re.finditer(r"\bfunction\s*\*?\s*(\w+)\s*\(|(?<![\w.$])['\"]?([\w-]+)['\"]?\s*[:=]\s*(?:async\s*)?"
                         r"(?=(?:function\b|\w+\s*=>|\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\)\s*=>|"
                         r"[A-Za-z_$][\w$]*\s*[,}]))|"
                         r"(?<=[{,\n])\s*(?:async\s+)?(\w+)\s*\((?=[^()\n]*\)\s*\{)", code):
        name = next(x for x in m.groups() if x)
        if name in ("if", "for", "while", "switch", "catch", "function"):
            continue
        brace = code.find("{", m.end())
        if m.group(1) or m.group(3):
            end = _until(code, brace + 1, "")[0] if brace >= 0 else m.end()
        else:
            end = _until(code, m.end(), ",;")[0]
        out.setdefault(name, (m.start(), end))
    return out


@lru_cache(maxsize=64)
def branch_of(code: str, word: str, python: bool) -> str:
    """The text the mode `word` runs, with the functions it calls; "" when a write switch guards it."""
    branches, functions = _branches(code, python), _functions(code, python)
    mine = [(s, e, cond) for w, s, e, cond in branches if w == word]
    if not mine and word in functions:  # a table of modes: { decide: async () => ... }, {'decide': do_decide}
        mine = [(*functions[word], code[slice(*functions[word])])]
    if not mine:
        return ""
    first = min(s for s, _, _ in mine)
    spans = [(s, e) for _, s, e, _ in branches] + list(functions.values())

    def elsewhere(at: int) -> bool:
        """Inside another mode or function than the one the branch is in."""
        return any(s <= at < e and not s <= first < e for s, e in spans)

    # names that hold the switch: RUN = argv.includes('--run'); the mode variable itself is none
    modes = set(re.findall(rf"([\w$]+)\s*===?\s*{_Q}{re.escape(word)}{_Q}", code))
    names = {m.group(1) for m in re.finditer(r"(?<![\w.$-])([A-Za-z_]\w*)\s*=(?![=>])([^;\n]*)", code)
             if (HAS_SWITCH.search(m.group(2)) or PARSED.search(m.group(2))) and not elsewhere(m.start())} - modes
    named = re.compile(rf"(?<![\w.$'\"`-])(?:{'|'.join(map(re.escape, names))})\b") if names else None

    def guarded(text: str) -> bool:
        return bool(HAS_SWITCH.search(text) or PARSED.search(text) or (named and named.search(text)))

    texts, done = [cond for _, _, cond in mine], set()
    for _ in range(DEPTH):
        called = set(re.findall(r"(?<![\w.$])([A-Za-z_]\w*)\b(?=\s*[(,}]|\s*$)", "\n".join(texts))) & set(functions)
        texts += [code[slice(*functions[n])] for n in sorted(called - done)]
        done |= called
    text = "\n".join(texts)
    if guarded(text):
        return ""
    # a guard on the way to the branch: if (!RUN) { ...; return; }
    for m in re.finditer(r"\bif\b", code[:first]):
        if elsewhere(m.start()):
            continue
        end = _block(code, m.end() if python else code.find("(", m.end()) + 1, python)
        if end <= first and guarded(code[m.start():end].split("\n")[0]) and STOPS.search(code[m.start():end]):
            return ""
    return text
