"""Static description of the dialog system being designed.

Lab 5 is a *design* lab — there is no NL inference. We just deliver:
- a chat UI mockup,
- a logical scenario (Mermaid flowchart),
- a data structure description,
- documentation of the intent / slot / dialog state model.

This module hands those artefacts to the templates as Python objects so
they stay versioned together with the code.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class IntentSpec:
    name: str
    description: str
    examples: list[str]
    slots: list[str] = field(default_factory=list)


INTENTS: list[IntentSpec] = [
    IntentSpec(
        name="greet",
        description="The user opens the conversation.",
        examples=["hi", "hello", "good evening", "hey there"],
    ),
    IntentSpec(
        name="ask_overview",
        description="The user wants a high-level description of a sport.",
        examples=[
            "What can you tell me about basketball?",
            "Give me an overview of football",
        ],
        slots=["sport"],
    ),
    IntentSpec(
        name="ask_rules",
        description="The user wants the rules of a sport.",
        examples=[
            "What are the rules of tennis?",
            "How is volleyball played?",
        ],
        slots=["sport"],
    ),
    IntentSpec(
        name="ask_history",
        description="The user wants the historical background of a sport.",
        examples=[
            "When was hockey invented?",
            "Who created basketball?",
        ],
        slots=["sport"],
    ),
    IntentSpec(
        name="ask_player",
        description="The user wants information about a specific athlete.",
        examples=[
            "Who is Lionel Messi?",
            "Tell me about Michael Jordan.",
        ],
        slots=["player"],
    ),
    IntentSpec(
        name="ask_team",
        description="The user wants information about a team.",
        examples=[
            "What can you tell me about Real Madrid?",
            "Who plays for Manchester United?",
        ],
        slots=["team"],
    ),
    IntentSpec(
        name="ask_event",
        description="The user wants information about an event.",
        examples=["When are the next Olympics?", "Tell me about the World Cup."],
        slots=["event"],
    ),
    IntentSpec(
        name="thanks",
        description="The user thanks the system.",
        examples=["thanks", "thank you", "appreciate it"],
    ),
    IntentSpec(
        name="farewell",
        description="The user closes the conversation.",
        examples=["bye", "goodbye", "see you", "that's all"],
    ),
    IntentSpec(
        name="fallback",
        description="No intent matched.",
        examples=[],
    ),
]


SCENARIO_MERMAID = """flowchart TD
    Start([User opens chat]) --> Greet[System: greeting + topic suggestions]
    Greet --> Listen{Wait for user input}
    Listen -->|greet| Greet
    Listen -->|ask_overview / ask_rules / ask_history| ResolveSport{Sport slot filled?}
    ResolveSport -->|yes| LookupSport[Look up KB by sport]
    ResolveSport -->|no| AskSport[System: which sport do you mean?]
    AskSport --> Listen
    LookupSport --> Answer[System: answer + follow-up suggestions]
    Listen -->|ask_player| ResolvePlayer{Player slot filled?}
    ResolvePlayer -->|yes| LookupPlayer[Look up KB by player]
    ResolvePlayer -->|no| AskPlayer[System: which player?]
    AskPlayer --> Listen
    LookupPlayer --> Answer
    Listen -->|ask_team / ask_event| LookupOther[Look up KB by team / event]
    LookupOther --> Answer
    Listen -->|fallback| ClarifyFallback[System: clarify + show topic suggestions]
    ClarifyFallback --> Listen
    Answer --> Listen
    Listen -->|thanks| Acknowledge[System: you're welcome]
    Acknowledge --> Listen
    Listen -->|farewell| Bye([System: goodbye])
"""


DATA_STRUCTURES = {
    "Session": {
        "session_id": "UUID",
        "user_id": "string",
        "started_at": "ISO datetime",
        "history": "list[Turn]",
        "context": "DialogContext",
    },
    "Turn": {
        "speaker": "user | system",
        "text": "string",
        "intent": "string (optional)",
        "slots": "dict[str, str]",
        "timestamp": "ISO datetime",
    },
    "DialogContext": {
        "current_topic": "string (sport / player / team / event)",
        "last_intent": "string",
        "pending_slot": "string (slot the system is waiting for)",
        "kb_focus": "string (KB entry currently in focus)",
    },
    "KBEntry": {
        "id": "string",
        "type": "sport | player | team | event",
        "name": "string",
        "facts": "dict[str, str]",
        "aliases": "list[str]",
    },
}
