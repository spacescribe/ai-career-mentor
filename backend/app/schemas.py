from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class StrictSchemaModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Profile(StrictSchemaModel):
    target_role: str | None
    timeline: str | None
    current_role: str | None
    experience_depth: str | None
    strengths: list[str]
    weaknesses: list[str]
    projects: list[str]
    interview_focus: str | None

    @classmethod
    def empty(cls) -> "Profile":
        return cls(
            target_role=None,
            timeline=None,
            current_role=None,
            experience_depth=None,
            strengths=[],
            weaknesses=[],
            projects=[],
            interview_focus=None,
        )


class Gaps(StrictSchemaModel):
    strengths: list[str]
    criticalGaps: list[str]
    mediumGaps: list[str]
    optionalEnhancements: list[str]

    @classmethod
    def empty(cls) -> "Gaps":
        return cls(
            strengths=[],
            criticalGaps=[],
            mediumGaps=[],
            optionalEnhancements=[],
        )


class RoadmapItem(StrictSchemaModel):
    week: int
    focus: str
    outcome: str
    deliverable: str


class MentorState(StrictSchemaModel):
    profile: Profile = Field(default_factory=Profile.empty)
    gaps: Gaps = Field(default_factory=Gaps.empty)
    roadmap: list[RoadmapItem] = Field(default_factory=list)
    interviewPrompt: str = ""


class MentorTurn(StrictSchemaModel):
    assistantMessage: str
    completed: bool
    profile: Profile
    gaps: Gaps
    roadmap: list[RoadmapItem]
    interviewPrompt: str


class InterviewFeedback(StrictSchemaModel):
    clarity: int = Field(ge=1, le=10)
    technicalDepth: int = Field(ge=1, le=10)
    overall: int = Field(ge=1, le=10)
    strengths: list[str] = Field(min_length=2, max_length=4)
    improvements: list[str] = Field(min_length=2, max_length=5)


class SessionRecord(StrictSchemaModel):
    id: str
    created_at: str
    messages: list[dict[str, str]] = Field(default_factory=list)
    state: MentorState = Field(default_factory=MentorState)
    completed: bool = False


class StartSessionResponse(StrictSchemaModel):
    sessionId: str
    assistantMessage: str
    completed: bool
    profile: Profile
    gaps: Gaps
    roadmap: list[RoadmapItem]
    interviewPrompt: str


class ChatRequest(StrictSchemaModel):
    sessionId: str
    message: str


class ChatResponse(StartSessionResponse):
    pass


class InterviewRequest(StrictSchemaModel):
    sessionId: str
    answer: str


class InterviewResponse(StrictSchemaModel):
    feedback: InterviewFeedback
