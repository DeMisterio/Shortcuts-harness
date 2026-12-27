"""Small deterministic test data, unrelated to the live benchmark."""

import json

from workflow import attachment

SOURCES = {
    "index.html": '<p lang="en">File check</p>\n',
    "src/theme.css": "p { color: teal; }\n",
    "src/main.js": '  // Test 🚀\n    const a = "✨";\n',
}


def respond(f, role):
    if role == "Write":
        f.let("Reply", "")
        for path, body in SOURCES.items():
            with f.eq("Target", path):
                f.let("Reply", body)
    else:
        data = (
            {"plan": "Test exact file writes", "paths": list(SOURCES)}
            if role == "Plan"
            else {
                "status": "PASS",
                "feedback": "fixture",
                "contract": "no exports",
                "report": "Fixture only",
            }
        )
        f.let("Stub", json.dumps(data, ensure_ascii=False))
        f.bind("Reply", f.output("detect.dictionary", "Dictionary", WFInput=attachment("Stub")))
