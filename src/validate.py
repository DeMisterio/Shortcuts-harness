"""Structural checks on the actual serialized workflow, including branch-local outputs."""

import uuid

from inspect_workflow import ACTIONS, ID, PARAM, PREFIX, listing

ALLOWED = set(
    "comment date format.date choosefrommenu choosefromlist conditional repeat.count repeat.each ask askllm alert "
    "exit gettext text.match text.replace detect.text detect.dictionary dictionary getvalueforkey makezip "
    "setvalueforkey setvariable math documentpicker.open documentpicker.save setitemname file.select notification".split()
)
GROUPS = {"choosefrommenu", "conditional", "repeat.each", "repeat.count"}


def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for x in obj.values():
            yield from walk(x)
    elif isinstance(obj, list):
        for x in obj:
            yield from walk(x)


def validate(w, legacy=False):
    stack = []
    ids = set()
    visible = set()
    names = set()
    errors = []
    writes = []
    actions = w[ACTIONS]

    def check(ok, msg):
        if not ok:
            errors.append(f"{i} {k} — {msg}")

    for i, a in enumerate(actions, 1):
        p = a[PARAM]
        k = a[ID].removeprefix(PREFIX)
        check(legacy or k in ALLOWED, "not allowed")
        m = p.get("WFControlFlowMode")
        group = p.get("GroupingIdentifier")
        check((k in GROUPS) == (m is not None), "control mode")
        if m is not None:
            check(m in (0, 1, 2) and group, "invalid block")
            if m == 0:
                check(group not in ids, "duplicate group")
                ids.add(group)
                stack.append((k, group, visible.copy(), []))
            elif stack:
                kind, uid, before, cases = stack[-1]
                check((k, group) == (kind, uid), "unpaired block")
                visible = before.copy()
                if m == 1:
                    check(k == "choosefrommenu" or (k == "conditional" and not cases), "unexpected else")
                    cases.append(p.get("WFMenuItemTitle"))
                else:
                    stack.pop()
                    if k == "choosefrommenu":
                        start = next(
                            x[PARAM] for x in actions if x[PARAM].get("GroupingIdentifier") == uid
                        )
                        check(cases == start["WFMenuItems"], "menu mismatch")
            else:
                check(False, "unexpected end")
        for d in walk(p):
            if d.get("Type") == "ActionOutput":
                check(d.get("OutputUUID") in visible, "unresolved or forward output")
            if d.get("Type") == "Variable" and "VariableName" in d:
                n = d["VariableName"]
                check(
                    n in names or (n == "Repeat Item" and any(s[0] == "repeat.each" for s in stack)),
                    f"unknown variable {n}",
                )
            if d.get("WFSerializationType") == "WFTextTokenString":
                v = d["Value"]
                s = v["string"]
                positions = {
                    f"{{{len(s[:j].encode('utf-16-le')) // 2}, 1}}"
                    for j, c in enumerate(s)
                    if c == "\ufffc"
                }
                check(positions == set(v.get("attachmentsByRange", {})), "bad NSRange")
        if "UUID" in p:
            uid = p["UUID"]
            check(uid not in ids and str(uuid.UUID(uid)).upper() == uid, "duplicate or invalid UUID")
            ids.add(uid)
            visible.add(uid)
        if k == "setvariable":
            names.add(p["WFVariableName"])
            check(
                p["WFInput"].get("WFSerializationType") == "WFTextTokenAttachment", "missing attachment"
            )
        if k == "text.replace":
            check(
                p["WFInput"].get("WFSerializationType") == "WFTextTokenString",
                "Replace Text needs a text token",
            )
        if k == "setvalueforkey":
            writes.append(i)
            check(p.get("WFDictionaryKey") and p.get("WFDictionaryValue"), "empty literal key/value")
            nxt = actions[i] if i < len(actions) else {}
            check(
                nxt.get(ID) == PREFIX + "setvariable"
                and nxt[PARAM]["WFVariableName"] == p["WFDictionary"]["Value"]["VariableName"]
                and nxt[PARAM]["WFInput"]["Value"].get("OutputUUID") == p["UUID"],
                "mutation dropped",
            )
        if k == "documentpicker.open":
            check("WFGetFilePath" in p, "missing path")
        if k == "choosefromlist" and not legacy:
            check(p.get("WFChooseFromListActionSelectMultiple") is False, "multiple project selection")
            check(p.get("WFInput", {}).get("WFSerializationType") == "WFTextTokenAttachment",
                  "missing project list")
        if k == "documentpicker.save" and not legacy:
            dest = p["WFFileDestinationPath"]
            path = dest if isinstance(dest, str) else dest["Value"]["string"]
            check(
                path.startswith(("Iphone-VideCode/", "Iphone-VideCode-Tests/")) and ".." not in path,
                "destination",
            )
            check(
                actions[i - 2][ID] == PREFIX + "setitemname"
                and actions[i - 2][PARAM]["UUID"] == p["WFInput"]["Value"]["OutputUUID"],
                "unnamed file",
            )
    check(not stack, "unterminated block")
    return errors, writes


def audit(w, legacy=False):
    errors, writes = validate(w, legacy)
    lines = list(listing(w))
    return (
        "\n".join(
            [
                f"{len(lines)} actions, {len(writes)} dictionary mutations, {len(errors)} findings",
                *errors,
                *(lines[i - 1] for i in writes),
            ]
        )
        + "\n"
    )
