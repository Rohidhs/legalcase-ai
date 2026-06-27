from pydantic import BaseModel, Field


class ConversationTurn(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str


class IntakeMessageRequest(BaseModel):
    message: str = Field(min_length=1)
    # Frontend keeps the running transcript and resends it each turn — see
    # README note on why chat history isn't persisted server-side in Phase 2.
    history: list[ConversationTurn] = Field(default_factory=list)


class IntakeMessageResponse(BaseModel):
    reply: str
    extracted_facts: dict[str, str]
    is_complete: bool
