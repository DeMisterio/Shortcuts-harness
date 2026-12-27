"""Small interpreter for our serialized action subset, not a Shortcuts runtime."""

import json
import re

from inspect_workflow import ACTIONS, ID, PARAM, PREFIX


def string(value):
    if isinstance(value, list):
        return "\n".join(map(string, value))
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return "" if value is None else str(value)


class Exit(Exception):
    pass


class Simulator:
    def __init__(self, w, files=None):
        self.files = {} if files is None else files
        self.actions = w[ACTIONS]
        self.blocks = {}
        for i, a in enumerate(self.actions):
            p = a[PARAM]
            if "GroupingIdentifier" in p:
                self.blocks.setdefault(p["GroupingIdentifier"], []).append(i)
        self.writes = []
        self.alerts = []
        self.calls = []
        self.engines = []
        self.menus = []
        self.projects = []
        self.v = {}
        self.out = {}

    def value(self, x):
        if not isinstance(x, dict):
            return x
        if x.get("Type") == "Variable":
            if "Variable" in x:
                return self.value(x["Variable"])
            return self.v.get(x["VariableName"], "")
        if x.get("Type") == "ActionOutput":
            return self.out[x["OutputUUID"]]
        if x.get("WFSerializationType") == "WFTextTokenAttachment":
            return self.value(x["Value"])
        if x.get("WFSerializationType") == "WFTextTokenString":
            v = x["Value"]
            refs = iter(
                sorted(v["attachmentsByRange"].items(), key=lambda kv: int(kv[0][1:].split(",")[0]))
            )
            return re.sub("\ufffc", lambda _: string(self.value(next(refs)[1])), v["string"])
        raise ValueError(x)

    def run(
        self,
        mode="new",
        model=None,
        session="20260101-010101-100",
        goal="Create a demo.",
        choice="",
        change="Fix appearance",
        title="Demo",
        engine="Cloud",
        project=None,
        action="resume",
    ):
        self.title, self.engine = title, engine
        self.project, self.action = project, action
        self.mode, self.model, self.session, self.goal, self.choice, self.change = (
            mode,
            model,
            session,
            goal,
            choice,
            change,
        )
        try:
            self.execute(0, len(self.actions))
        except Exit:
            pass
        return self

    def execute(self, i, end):
        while i < end:
            a = self.actions[i]
            k = a[ID].removeprefix(PREFIX)
            p = a[PARAM]

            def get(key):
                return self.value(p.get(key))

            x = get("WFInput")
            y = None
            if "GroupingIdentifier" in p:
                bounds = self.blocks[p["GroupingIdentifier"]]
                last = bounds[-1]
                if k == "choosefrommenu":
                    self.menus.append((get("WFMenuPrompt"), get("WFMenuItems")))
                    cases = {
                        self.actions[n + 1][PARAM]["WFTextActionText"]: j
                        for j, n in enumerate(bounds[1:-1], 1)
                    }
                    route = "tools" if self.mode in ("settings", "test", "recover") else "current"
                    selection = next(s for s in (self.mode, route, self.action, self.choice, self.engine)
                                     if s in cases)
                    j = cases[selection]
                    self.execute(bounds[j] + 1, bounds[j + 1])
                elif k == "conditional":
                    cond = p["WFCondition"]
                    test = (
                        bool(x) if cond in (100, 101) else string(x) == get("WFConditionalActionString")
                    )
                    if cond in (101, 5):
                        test = not test
                    if test:
                        self.execute(i + 1, bounds[1])
                    elif len(bounds) == 3:
                        self.execute(bounds[1] + 1, last)
                elif k == "repeat.count":
                    for _ in range(int(get("WFRepeatCount"))):
                        self.execute(i + 1, last)
                elif k == "repeat.each":
                    for item in x if isinstance(x, list) else [x]:
                        self.v["Repeat Item"] = item
                        self.execute(i + 1, last)
                else:
                    raise ValueError(k)
                i = last + 1
                continue
            if k == "gettext":
                y = get("WFTextActionText")
            elif k == "setvariable":
                self.v[p["WFVariableName"]] = x
            elif k == "date":
                y = self.session
            elif k == "format.date":
                y = self.session
            elif k == "ask":
                y = (
                    self.title
                    if get("WFAskActionPrompt").startswith("Project name")
                    else self.change
                    if self.v["Mode"] == "edit"
                    else self.goal
                )
            elif k == "choosefromlist":
                self.projects = x if isinstance(x, list) else [x]
                y = self.project or self.projects[0]
                assert y in self.projects, (y, self.projects)
            elif k == "askllm":
                self.engines.append(get("WFLLMModel"))
                self.calls.append(get("WFLLMPrompt"))
                y = self.model(self.v) if callable(self.model) else next(self.model)
            elif k == "text.match":
                y = [
                    m[0]
                    for m in re.finditer(get("WFMatchTextPattern").replace(r"\z", r"\Z"), get("text"))
                ]
            elif k == "text.replace":
                pat = get("WFReplaceTextFind").replace(r"\z", r"\Z")
                repl = get("WFReplaceTextReplace").replace("$1", r"\g<1>").replace("$2", r"\g<2>")
                y = re.sub(pat, repl, x)
            elif k == "math":
                y = int(x) + 1
            elif k == "dictionary":
                y = {}
            elif k == "getvalueforkey":
                y = x.get(get("WFDictionaryKey"), "") if isinstance(x, dict) else ""
            elif k == "setvalueforkey":
                key, val = get("WFDictionaryKey"), get("WFDictionaryValue")
                assert key and val.strip(), (i + 1, key, val)
                y = {**get("WFDictionary"), key: val}
            elif k == "detect.text":
                y = string(x)
            elif k == "detect.dictionary":
                y = json.loads(x)
            elif k == "documentpicker.open":
                path = get("WFGetFilePath")
                y = self.files.get(
                    path, path if any(f.startswith(path + "/") for f in self.files) else ""
                )
            elif k == "makezip":
                y = {f[len(x) + 1 :]: v for f, v in self.files.items() if f.startswith(x + "/")}
            elif k == "file.select":
                y = self.files[self.choice]
            elif k == "setitemname":
                y = (get("WFName"), x)
            elif k == "documentpicker.save":
                path = get("WFFileDestinationPath")
                assert x[0] == path.split("/")[-1] and ".." not in path
                self.files[path] = x[1]
                self.writes.append(path)
                y = path
            elif k == "alert":
                self.alerts.append(get("WFAlertActionMessage"))
            elif k == "exit":
                raise Exit()
            elif k not in ("notification", "comment"):
                raise ValueError(k)
            if "UUID" in p:
                self.out[p["UUID"]] = y
            i += 1
