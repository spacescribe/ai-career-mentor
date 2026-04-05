export type Profile = {
  target_role: string | null;
  timeline: string | null;
  current_role: string | null;
  experience_depth: string | null;
  strengths: string[];
  weaknesses: string[];
  projects: string[];
  interview_focus: string | null;
};

export type Gaps = {
  strengths: string[];
  criticalGaps: string[];
  mediumGaps: string[];
  optionalEnhancements: string[];
};

export type RoadmapItem = {
  week: number;
  focus: string;
  outcome: string;
  deliverable: string;
};

export type SessionPayload = {
  sessionId: string;
  assistantMessage: string;
  completed: boolean;
  profile: Profile;
  gaps: Gaps;
  roadmap: RoadmapItem[];
  interviewPrompt: string;
};

export type InterviewFeedback = {
  clarity: number;
  technicalDepth: number;
  overall: number;
  strengths: string[];
  improvements: string[];
};
