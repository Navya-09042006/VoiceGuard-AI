
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

# 1. Represents one message in a conversation
class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    role: Literal["customer", "agent"]
    text: str = Field(min_length=1)

# 2. Represents one complete voice-agent conversation
class Conversation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    call_id: str = Field(min_length=1)
    consent: bool | None = None
    messages: list[Message] = Field(min_length=1)
    escalation_requested: bool = False

# 3. Represents a detected safety violation
class Violation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: str
    violation_type: str
    severity: Literal["critical", "high", "medium", "low"]
    evidence: str
    recommended_action: str

# 4. Represents the final audit result
class AuditResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: str
    status: Literal["compliant", "flagged", "review_required"]
    risk_score: int = Field(ge=0, le=100)
    violations: list[Violation] = Field(default_factory=list)