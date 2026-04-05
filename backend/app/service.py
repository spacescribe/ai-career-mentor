from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from .openrouter import OpenRouterClient
from .schemas import (
    ChatResponse,
    InterviewFeedback,
    MentorTurn,
    SessionRecord,
    StartSessionResponse,
)


MENTOR_TURN_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "assistantMessage": {"type": "string"},
        "completed": {"type": "boolean"},
        "profile": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "target_role": {"type": ["string", "null"]},
                "timeline": {"type": ["string", "null"]},
                "current_role": {"type": ["string", "null"]},
                "experience_depth": {"type": ["string", "null"]},
                "strengths": {"type": "array", "items": {"type": "string"}},
                "weaknesses": {"type": "array", "items": {"type": "string"}},
                "projects": {"type": "array", "items": {"type": "string"}},
                "interview_focus": {"type": ["string", "null"]},
            },
            "required": [
                "target_role",
                "timeline",
                "current_role",
                "experience_depth",
                "strengths",
                "weaknesses",
                "projects",
                "interview_focus",
            ],
        },
        "gaps": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "strengths": {"type": "array", "items": {"type": "string"}},
                "criticalGaps": {"type": "array", "items": {"type": "string"}},
                "mediumGaps": {"type": "array", "items": {"type": "string"}},
                "optionalEnhancements": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["strengths", "criticalGaps", "mediumGaps", "optionalEnhancements"],
        },
        "roadmap": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "week": {"type": "integer"},
                    "focus": {"type": "string"},
                    "outcome": {"type": "string"},
                    "deliverable": {"type": "string"},
                },
                "required": ["week", "focus", "outcome", "deliverable"],
            },
        },
        "interviewPrompt": {"type": "string"},
    },
    "required": [
        "assistantMessage",
        "completed",
        "profile",
        "gaps",
        "roadmap",
        "interviewPrompt",
    ],
}


INTERVIEW_FEEDBACK_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "clarity": {"type": "integer", "minimum": 1, "maximum": 10},
        "technicalDepth": {"type": "integer", "minimum": 1, "maximum": 10},
        "overall": {"type": "integer", "minimum": 1, "maximum": 10},
        "strengths": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 2,
            "maxItems": 4,
        },
        "improvements": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 2,
            "maxItems": 5,
        },
    },
    "required": ["clarity", "technicalDepth", "overall", "strengths", "improvements"],
}


class MentorService:
    def __init__(self) -> None:
        self.client = OpenRouterClient()
        self.sessions: dict[str, SessionRecord] = {}

    def create_session(self) -> SessionRecord:
        session = SessionRecord(
            id=str(uuid4()),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.sessions[session.id] = session
        return session

    def get_session(self, session_id: str) -> SessionRecord:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError(f"Unknown session: {session_id}")
        return session

    def _mentor_messages(self, session: SessionRecord) -> list[dict[str, str]]:
        return [
            {
                "role": "system",
                "content": (
                    "You are an AI career mentor orchestrator. For every turn, update the user's "
                    "professional profile, infer real skill gaps, produce an actionable roadmap, and ask "
                    "exactly one best next question unless discovery is complete. Base everything on the "
                    "conversation and your model reasoning, not templates or canned heuristics. Keep the "
                    "assistant message concise, mentor-like, and practical."
                ),
            },
            {
                "role": "system",
                "content": (
                    "Return fully populated structured state each turn. Set completed=true only when you "
                    "have enough information to give a credible profile, gap analysis, roadmap, and "
                    "interview prompt. Before that, keep completed=false and ask one focused follow-up question."
                ),
            },
            {
                "role": "system",
                "content": f"Current structured state:\n{session.state.model_dump_json(indent=2)}",
            },
            *session.messages,
        ]

    async def start_session(self) -> StartSessionResponse:
        session = self.create_session()
        turn = await self.client.complete_json(
            messages=self._mentor_messages(session),
            schema_name="mentor_turn",
            schema=MENTOR_TURN_SCHEMA,
            response_model=MentorTurn,
            temperature=0.3,
            max_tokens=1800,
        )
        session.state.profile = turn.profile
        session.state.gaps = turn.gaps
        session.state.roadmap = turn.roadmap
        session.state.interviewPrompt = turn.interviewPrompt
        session.completed = turn.completed
        session.messages.append({"role": "assistant", "content": turn.assistantMessage})

        return StartSessionResponse(
            sessionId=session.id,
            assistantMessage=turn.assistantMessage,
            completed=turn.completed,
            profile=turn.profile,
            gaps=turn.gaps,
            roadmap=turn.roadmap,
            interviewPrompt=turn.interviewPrompt,
        )

    async def handle_chat(self, session_id: str, message: str) -> ChatResponse:
        if not message.strip():
            raise ValueError("Message is required.")

        session = self.get_session(session_id)
        session.messages.append({"role": "user", "content": message.strip()})

        turn = await self.client.complete_json(
            messages=self._mentor_messages(session),
            schema_name="mentor_turn",
            schema=MENTOR_TURN_SCHEMA,
            response_model=MentorTurn,
            temperature=0.3,
            max_tokens=1800,
        )

        session.state.profile = turn.profile
        session.state.gaps = turn.gaps
        session.state.roadmap = turn.roadmap
        session.state.interviewPrompt = turn.interviewPrompt
        session.completed = turn.completed
        session.messages.append({"role": "assistant", "content": turn.assistantMessage})

        return ChatResponse(
            sessionId=session.id,
            assistantMessage=turn.assistantMessage,
            completed=turn.completed,
            profile=turn.profile,
            gaps=turn.gaps,
            roadmap=turn.roadmap,
            interviewPrompt=turn.interviewPrompt,
        )

    async def review_interview(self, session_id: str, answer: str) -> InterviewFeedback:
        if not answer.strip():
            raise ValueError("Interview answer is required.")

        session = self.get_session(session_id)
        return await self.client.complete_json(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an interview coach. Score the answer realistically and provide practical, "
                        "concrete feedback. Avoid generic advice."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Candidate context:\n{session.state.profile.model_dump_json(indent=2)}\n\n"
                        f"Interview prompt:\n{session.state.interviewPrompt or 'No prompt saved yet.'}\n\n"
                        f"Candidate answer:\n{answer.strip()}"
                    ),
                },
            ],
            schema_name="interview_feedback",
            schema=INTERVIEW_FEEDBACK_SCHEMA,
            response_model=InterviewFeedback,
            temperature=0.2,
            max_tokens=1000,
        )
