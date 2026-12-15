from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import textguard


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ResponseAction(StrictModel):
    """How a turn ends.

    Verdicts, report consent and every legal or safety wording stay reviewed copy: they reach the
    user only through tool result handles. The model may add its own conversational words, but
    only in `text`, and only in the two shapes below. `textguard` rejects anything that reads
    like a verdict, a label for a person, a link, a phone number or a numbered menu.

    - kind="reply": a plain conversational answer (no tool result involved).
    - kind="results": reviewed tool results, optionally introduced by a short `text`.
    """

    kind: Literal["results", "clarify", "advice", "handoff", "language", "reply"]
    handles: list[str] = Field(default_factory=list, max_length=10)
    catalog: Literal["number", "purpose", "text", "unavailable", "next_steps", "help"] = (
        "unavailable"
    )
    text: str = Field(default="", max_length=textguard.MAX_CHARS)

    @model_validator(mode="after")
    def _text_only_where_allowed(self):
        if self.kind == "reply":
            if self.handles or not self.text.strip():
                raise ValueError("reply needs text and no handles")
        elif self.text and self.kind != "results":
            raise ValueError("text is only for reply and results")
        if self.text and (rule := textguard.violation(self.text)):
            raise ValueError(f"text rejected: {rule}")
        return self


def action_from_content(content: object, handles: list[str] | None = None) -> ResponseAction:
    """The model's final message as a ResponseAction.

    A JSON object is the intended shape. Models often just write the answer, so plain prose is
    accepted as the reply (introducing any tool results already obtained). The same text guard
    applies either way.
    """
    text = content.strip() if isinstance(content, str) else ""
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    if text.startswith("{"):
        return ResponseAction.model_validate_json(text)
    if handles:
        return ResponseAction(kind="results", handles=list(handles)[:10], text=text)
    return ResponseAction(kind="reply", text=text)


class Numbers(StrictModel):
    numbers: list[str] = Field(min_length=1, max_length=10)


class Advice(StrictModel):
    topic: Literal["next_steps", "help"]


class Pattern(StrictModel):
    topic: Literal[
        "upfront_payment",
        "urgency",
        "delivery_intermediary",
        "payee_mismatch",
        "refuses_cod_or_meeting",
        "price_too_low",
    ]


class NameLookup(StrictModel):
    name: str = Field(min_length=2, max_length=100)
    operator: Literal["momo", "om", "unknown"]


class MediaReference(StrictModel):
    media_ref: Literal["current_image"]


class ImageRead(MediaReference):
    task: Literal["phone_numbers", "payment_amounts"]


class ImageObservation(StrictModel):
    numbers: list[str] = Field(max_length=10)
    amounts_xaf: list[int] = Field(max_length=10)
    uncertain: bool


class Handoff(StrictModel):
    intent: Literal["report", "appeal"]


class Language(StrictModel):
    lang: Literal["fr", "en", "pcm"]


class NoArgs(StrictModel):
    pass


class AgentDenied(Exception):
    """Content-free failure; the outer graph renders a reviewed fallback."""


class ModelUnavailable(AgentDenied):
    pass
