from pydantic import BaseModel

class MeetingResponse(BaseModel):
    summary: str
    next_steps: list[str]
    risks: list[str]
    tasks: list[str]
    sentiment: str