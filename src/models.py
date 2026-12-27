"""Static Use Model parameters used by the macOS 27 / iOS 27 editor."""

from workflow import Flow, token

MODELS = {
    "Cloud": "Apple Intelligence",
    "Cloud Pro": "Apple Intelligence Pro",
    "On-Device": "Apple Intelligence on Device",
    "ChatGPT": "ChatGPT",
}
CHOICES = {
    "Cloud · Apple Intelligence": "Cloud",
    "Cloud Pro · Larger context": "Cloud Pro",
    "On-Device · Local generation": "On-Device",
    "ChatGPT · Share task and code with the extension": "ChatGPT",
    "Auto · Cloud, then On-Device": "Auto",
}


def call(f, model, kind):
    f.bind(
        "Reply",
        f.output(
            "askllm",
            "Response",
            FollowUp=False,
            WFLLMModel=MODELS[model],
            WFAllowWebSearch=False,
            WFLLMPrompt=token("@{Prompt}"),
            WFGenerativeResultType=kind,
        ),
    )


def probe():
    f = Flow()
    for model in ("Cloud", "Cloud Pro", "On-Device", "ChatGPT"):
        f.let("Prompt", "Reply only with the word Ready.")
        call(f, model, "Text")
        f.let("Result", model + " — @{Reply}")
        leaf = model.replace(" ", "-") + ".txt"
        f.save("Result", leaf, "Iphone-VideCode-Tests/Models/" + leaf)
    f.text("Test finished")
    return f


if __name__ == "__main__":
    probe().write("Iphone-VideCode-Models")
