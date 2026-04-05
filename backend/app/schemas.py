from __future__ import annotations

from pydantic import BaseModel, Field


class Profile(BaseModel):
    target_role: str | None = None
    timeline: str | None = None
    current_role: str | None = None
    experience_depth: str | None = None
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    interview_focus: str | None = None


class Gaps(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    criticalGaps: list[str] = Field(default_factory=list)
    mediumGaps: list[str] = Field(default_factory=list)
    optionalEnhancements: list[str] = Field(default_factory=list)


class RoadmapItem(BaseModel):
    week: int
    focus: str
    outcome: str
    deliverable: str


class MentorState(BaseModel):
    profile: Profile = Field(default_factory=Profile)
    gaps: Gaps = Field(default_factory=Gaps)
    roadmap: list[RoadmapItem] = Field(default_factory=list)
    interviewPrompt: str = ""


class MentorTurn(BaseModel):
    assistantMessage: str
    completed: bool
    profile: Profile
    gaps: Gaps
    roadmap: list[RoadmapItem]
    interviewPrompt: str


class InterviewFeedback(BaseModel):
    clarity: int = Field(ge=1, le=10)
    technicalDepth: int = Field(ge=1, le=10)
    overall: int = Field(ge=1, le=10)
    strengths: list[str] = Field(min_length=2, max_length=4)
    improvements: list[str] = Field(min_length=2, max_length=5)


class SessionRecord(BaseModel):
    id: str
    created_at: str
    messages: list[dict[str, str]] = Field(default_factory=list)
    state: MentorState = Field(default_factory=MentorState)
    completed: bool = False


class StartSessionResponse(BaseModel):
    sessionId: str
    assistantMessage: str
    completed: bool
    profile: Profile
    gaps: Gaps
    roadmap: list[RoadmapItem]
    interviewPrompt: str


class ChatRequest(BaseModel):
    sessionId: str
    message: str


class ChatResponse(StartSessionResponse):
    pass


class InterviewRequest(BaseModel):
    sessionId: str
    answer: str


class InterviewResponse(BaseModel):
    feedback: InterviewFeedback
