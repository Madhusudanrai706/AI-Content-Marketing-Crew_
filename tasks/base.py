from dataclasses import dataclass, field
from crewai import Agent

@dataclass
class StageSpec:
    name: str                       # id used in outputs dict + ROUTE parsing
    agent: Agent
    desc: str                       # base instruction (first stage may contain {topic})
    expected: str
    upstream: list = field(default_factory=list)   # stage names this one depends on