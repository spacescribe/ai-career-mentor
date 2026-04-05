import type { InterviewFeedback, SessionPayload } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

async function parseResponse<T>(response: Response): Promise<T> {
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || data.error || "Request failed.");
  }
  return data as T;
}

export async function startSession(): Promise<SessionPayload> {
  const response = await fetch(`${API_BASE_URL}/session/start`, {
    method: "POST",
  });
  return parseResponse<SessionPayload>(response);
}

export async function sendChatMessage(sessionId: string, message: string): Promise<SessionPayload> {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ sessionId, message }),
  });
  return parseResponse<SessionPayload>(response);
}

export async function reviewInterviewAnswer(
  sessionId: string,
  answer: string,
): Promise<InterviewFeedback> {
  const response = await fetch(`${API_BASE_URL}/interview/review`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ sessionId, answer }),
  });
  const data = await parseResponse<{ feedback: InterviewFeedback }>(response);
  return data.feedback;
}
