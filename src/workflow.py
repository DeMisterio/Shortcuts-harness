"""Small typed helpers for building Apple Shortcuts action dictionaries."""

import plistlib
import re
import uuid
from contextlib import contextmanager

from inspect_workflow import ACTIONS, ID, PARAM, PREFIX, ROOT, listing


def ref(name):
    if isinstance(name, dict):
        return name
    return dict(Type="Variable", VariableName=name)


def attachment(name):
    return dict(WFSerializationType="WFTextTokenAttachment", Value=ref(name))


def token(template):
    # Only template interpolation, never parse model text. Apple uses NSRange.
    if not isinstance(template, str):
        return template
    refs = {}

    def insert(m):
        pos = len(template[: m.start()].encode("utf-16-le")) // 2
        pos -= sum(deleted)
        deleted.append(len(m[0]) - 1)
        refs[f"{{{pos}, 1}}"] = ref(m[1])
        return "\ufffc"

    deleted = []
    string = re.sub(r"@\{([A-Za-z0-9_ ]+)\}", insert, template)
    if not refs:
        return template
    return dict(
        WFSerializationType="WFTextTokenString", Value=dict(string=string, attachmentsByRange=refs)
    )


class Flow:
    def __init__(self):
        self.a = []
        self.w = {
            ACTIONS: self.a,
            "WFWorkflowMinimumClientVersionString": "900",
            "WFWorkflowMinimumClientVersion": 900,
            "WFWorkflowIcon": {"WFWorkflowIconStartColor": -43634177, "WFWorkflowIconGlyphNumber": 59870},
            "WFWorkflowClientVersion": "5206.0.6.502",
            "WFWorkflowHasOutputFallback": False,
            "WFWorkflowOutputContentItemClasses": [],
            "WFWorkflowInputContentItemClasses": [],
            "WFWorkflowImportQuestions": [],
            "WFWorkflowTypes": ["WFWorkflowTypeShowInSearch"],
            "WFQuickActionSurfaces": [],
            "WFWorkflowHasShortcutInputVariables": False,
        }
        self.seq = 0

    def uid(self):
        self.seq += 1
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"NoteCode/6/{self.seq}")).upper()

    def add(self, kind, **p):
        self.a.append({ID: kind if kind.startswith("com.apple.") else PREFIX + kind, PARAM: p})

    def output(self, kind, label, **p):
        uid = self.uid()
        self.add(kind, UUID=uid, **p)
        return dict(Type="ActionOutput", OutputUUID=uid, OutputName=label)

    def bind(self, name, value):
        self.add("setvariable", WFVariableName=name, WFInput=attachment(value))

    def text(self, s):
        return self.output("gettext", "Text", WFTextActionText=token(s))

    def let(self, name, s):
        self.bind(name, self.text(s))

    def match(self, source, pattern):
        return self.output(
            "text.match",
            "Matches",
            text=token("@{" + source + "}"),
            WFMatchTextPattern=pattern,
            WFMatchTextCaseSensitive=True,
        )

    def replace(self, source, pattern, replacement, **extra):
        return self.output(
            "text.replace",
            "Updated Text",
            WFInput=token("@{" + source + "}"),
            WFReplaceTextFind=pattern,
            WFReplaceTextReplace=replacement,
            WFReplaceTextRegularExpression=True,
            WFReplaceTextCaseSensitive=True,
            **extra,
        )

    def get(self, name, key, source="State"):
        self.bind(
            name,
            self.output(
                "getvalueforkey",
                "Dictionary Value",
                WFGetDictionaryValueType="Value",
                WFDictionaryKey=token(key),
                WFInput=attachment(source),
            ),
        )

    def put(self, key, value, source="State"):
        self.bind(
            source,
            self.output(
                "setvalueforkey",
                "Dictionary",
                WFDictionary=attachment(source),
                WFDictionaryKey=token(key),
                WFDictionaryValue=token(value),
            ),
        )

    @contextmanager
    def group(self, kind, **params):
        meta = dict(GroupingIdentifier=self.uid())
        self.add(kind, WFControlFlowMode=0, **meta, **params)

        def otherwise(**p):
            self.add(kind, WFControlFlowMode=1, **meta, **p)

        yield otherwise
        self.add(kind, WFControlFlowMode=2, **meta)

    def when(self, name, cond=100, value=None):
        if isinstance(name, str) and cond in (100, 101):
            name = self.match(name, r"\S")
        # Dictionary results can be untyped. A Match result always takes
        # the same 'has value' / 'no value' condition on iOS and macOS.
        if cond in (4, 5) and "@{" in value:
            # Compare two texts with a fixed pattern, never inject a value as regex.
            pair = token("@{" + name + "}␞" + value)
            name = self.output(
                "text.match",
                "Matches",
                text=pair,
                WFMatchTextPattern=r"(?s)\A(.*)␞\1\z",
                WFMatchTextCaseSensitive=True,
            )
            cond, value = (100 if cond == 4 else 101), None
        if cond in (4, 5):
            name = self.match(name, r"\A" + re.escape(value) + r"\z")
            cond, value = (100 if cond == 4 else 101), None
        p = {} if value is None else dict(WFConditionalActionString=token(value))
        return self.group(
            "conditional",
            WFInput=dict(Type="Variable", Variable=attachment(name)),
            WFCondition=cond,
            **p,
        )

    def eq(self, name, value):
        return self.when(name, 4, value)

    def write(self, name):
        (ROOT / "build").mkdir(exist_ok=True)
        (ROOT / "diagnostics").mkdir(exist_ok=True)
        path = ROOT / "build" / (name + "-unsigned.shortcut")
        path.write_bytes(plistlib.dumps(self.w, fmt=plistlib.FMT_BINARY, sort_keys=False))
        (ROOT / "diagnostics" / (name + ".txt")).write_text("\n".join(listing(self.w)) + "\n")
        print(path, len(self.a), "actions")
        return path

    def as_text(self, name, source):
        self.bind(name, self.output("detect.text", "Text", WFInput=attachment(source)))

    def save(self, name, leaf, dest):
        renamed = self.output(
            "setitemname",
            "Renamed Item",
            WFInput=attachment(name),
            WFName=token(leaf),
            Advanced=True,
            WFDontIncludeFileExtension=False,
        )
        return self.output(
            "documentpicker.save",
            "Saved File",
            WFInput=attachment(renamed),
            WFAskWhereToSave=False,
            WFSaveFileOverwrite=True,
            WFFileDestinationPath=token(dest),
        )

    def file(self, path):
        return self.output(
            "documentpicker.open", "File", WFGetFilePath=token(path), WFFileErrorIfNotFound=False
        )

    def number_up(self, name):
        result = self.output(
            "math",
            "Calculation Result",
            WFInput=attachment(name),
            WFMathOperation="+",
            WFMathOperand="1",
        )
        self.as_text(name, result)

    def empty_dict(self, name):
        self.bind(
            name,
            self.output(
                "dictionary",
                "Dictionary",
                WFItems=dict(
                    WFSerializationType="WFDictionaryFieldValue",
                    Value=dict(WFDictionaryFieldValueItems=[]),
                ),
            ),
        )

    def ask(self, name, prompt):
        self.bind(
            name,
            self.output(
                "ask",
                "Provided Input",
                WFAskActionPrompt=token(prompt),
                WFInputType="Text",
                WFAllowsMultilineText=True,
            ),
        )

    def session_label(self):
        date = self.output("date", "Date")
        value = token("@{Date}")
        value["Value"]["attachmentsByRange"]["{0, 1}"] = date
        self.bind("Session", self.output(
            "format.date", "Formatted Date", WFDate=value,
            WFDateFormatStyle="Custom", WFDateFormat="yyyyMMdd-HHmmss-SSS",
        ))

    def choose(self, name, items, prompt):
        self.bind(name, self.output(
            "choosefromlist", "Chosen Item", WFInput=attachment(items),
            WFChooseFromListActionPrompt=token(prompt), WFChooseFromListActionSelectMultiple=False,
        ))

    def menu(self, name, items, prompt="Choose an action"):
        with self.group("choosefrommenu", WFMenuItems=list(items), WFMenuPrompt=token(prompt)) as case:
            for label, value in items.items():
                case(WFMenuItemTitle=label)
                self.let(name, value)
