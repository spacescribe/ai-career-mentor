import { useState } from "react";
import type { FormEvent } from "react";
import { reviewInterviewAnswer, sendChatMessage, startSession } from "./api";
import "./styles.css";
import type { Gaps, InterviewFeedback, Profile, RoadmapItem } from "./types";

type Message = {
  role: "user" | "assistant";
  text: string;
};

const emptyProfile: Profile = {
  target_role: null,
  timeline: null,
  current_role: null,
  experience_depth: null,
  strengths: [],
  weaknesses: [],
  projects: [],
  interview_focus: null,
};

const emptyGaps: Gaps = {
  strengths: [],
  criticalGaps: [],
  mediumGaps: [],
  optionalEnhancements: [],
};

export default function App() {
  const [sessionId, setSessionId] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [profile, setProfile] = useState<Profile>(emptyProfile);
  const [gaps, setGaps] = useState<Gaps>(emptyGaps);
  const [roadmap, setRoadmap] = useState<RoadmapItem[]>([]);
  const [interviewPrompt, setInterviewPrompt] = useState(
    "Finish a bit more discovery and I’ll generate a role-aware interview prompt here.",
  );
  const [interviewFeedback, setInterviewFeedback] = useState<InterviewFeedback | null>(null);
  const [chatInput, setChatInput] = useState("");
  const [interviewAnswer, setInterviewAnswer] = useState("");
  const [status, setStatus] = useState("FastAPI backend required");
  const [busy, setBusy] = useState(false);

  async function beginSession() {
    setBusy(true);
    try {
      const data = await startSession();
      setSessionId(data.sessionId);
      setMessages([{ role: "assistant", text: data.assistantMessage }]);
      setProfile(data.profile);
      setGaps(data.gaps);
      setRoadmap(data.roadmap);
      setInterviewPrompt(data.interviewPrompt);
      setInterviewFeedback(null);
      setStatus(data.completed ? "Discovery complete" : "Discovery in progress");
      return data;
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Failed to start session.");
      return null;
    } finally {
      setBusy(false);
    }
  }

  async function handleChatSubmit(event: FormEvent) {
    event.preventDefault();
    const message = chatInput.trim();
    if (!message || busy) return;

    let activeSessionId = sessionId;
    if (!activeSessionId) {
      const session = await beginSession();
      if (!session) return;
      activeSessionId = session.sessionId;
    }

    const nextMessages = [...messages, { role: "user" as const, text: message }];
    setMessages(nextMessages);
    setChatInput("");
    setBusy(true);

    try {
      const data = await sendChatMessage(activeSessionId || sessionId, message);
      setSessionId(data.sessionId);
      setMessages([...nextMessages, { role: "assistant", text: data.assistantMessage }]);
      setProfile(data.profile);
      setGaps(data.gaps);
      setRoadmap(data.roadmap);
      setInterviewPrompt(data.interviewPrompt);
      setStatus(data.completed ? "Discovery complete" : "Discovery in progress");
    } catch (error) {
      setMessages([
        ...nextMessages,
        {
          role: "assistant",
          text: error instanceof Error ? error.message : "Failed to send message.",
        },
      ]);
    } finally {
      setBusy(false);
    }
  }

  async function handleInterviewSubmit(event: FormEvent) {
    event.preventDefault();
    const answer = interviewAnswer.trim();
    if (!answer || !sessionId || busy) return;

    setBusy(true);
    try {
      const feedback = await reviewInterviewAnswer(sessionId, answer);
      setInterviewFeedback(feedback);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Failed to review interview answer.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page-shell">
      <header className="hero">
        <div className="hero-copy">
          <p className="eyebrow">AI Career Mentor OS MVP</p>
          <h1>Your career mentor, roadmap builder, and interview coach in one loop.</h1>
          <p className="subcopy">
            Start with conversation, turn it into a profile, identify skill gaps, and leave with a practical next-step plan.
          </p>
          <div className="hero-actions">
            <button className="primary-button" onClick={() => void beginSession()} disabled={busy}>
              Start Discovery
            </button>
            <span className="status-badge">{status}</span>
          </div>
        </div>
        <div className="hero-panel">
          <p className="panel-title">MVP Flow</p>
          <ol>
            <li>Discover your target role and current baseline</li>
            <li>Synthesize a structured professional profile</li>
            <li>Diagnose high-leverage skill gaps</li>
            <li>Generate a weekly growth roadmap</li>
            <li>Practice one interview answer with feedback</li>
          </ol>
        </div>
      </header>

      <main className="workspace">
        <section className="chat-card">
          <div className="section-head">
            <div>
              <p className="section-kicker">Discovery Agent</p>
              <h2>Mentor Conversation</h2>
            </div>
            <button className="secondary-button" onClick={() => void beginSession()} disabled={busy}>
              New Session
            </button>
          </div>
          <div className="chat-log">
            {messages.map((message, index) => (
              <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
                {message.text}
              </div>
            ))}
          </div>
          <form className="chat-form" onSubmit={handleChatSubmit}>
            <textarea
              rows={3}
              placeholder="Share your current role, target role, strengths, weak spots, or recent projects..."
              value={chatInput}
              onChange={(event) => setChatInput(event.target.value)}
            />
            <button className="primary-button" type="submit" disabled={busy}>
              Send
            </button>
          </form>
        </section>

        <section className="insights-column">
          <article className="insight-card">
            <p className="section-kicker">Structured Output</p>
            <h3>Professional Profile</h3>
            <pre className="code-block">{JSON.stringify(profile, null, 2)}</pre>
          </article>

          <article className="insight-card">
            <p className="section-kicker">Gap Analysis</p>
            <h3>What to Improve Next</h3>
            <div className="list-block">
              {[
                ["Strengths", gaps.strengths],
                ["Critical Gaps", gaps.criticalGaps],
                ["Medium Gaps", gaps.mediumGaps],
                ["Optional Enhancements", gaps.optionalEnhancements],
              ].map(([label, items]) => (
                <div className="mini-card" key={label}>
                  <strong>{label}</strong>
                  <span>{(items as string[]).length ? (items as string[]).join(", ") : "None yet"}</span>
                </div>
              ))}
            </div>
          </article>

          <article className="insight-card">
            <p className="section-kicker">Roadmap</p>
            <h3>Weekly Plan</h3>
            <div className="list-block">
              {roadmap.length ? (
                roadmap.map((item) => (
                  <div className="mini-card" key={`${item.week}-${item.focus}`}>
                    <strong>
                      Week {item.week}: {item.focus}
                    </strong>
                    <span>{item.outcome}</span>
                    <span>{item.deliverable}</span>
                  </div>
                ))
              ) : (
                <div className="muted-text">No roadmap yet.</div>
              )}
            </div>
          </article>
        </section>
      </main>

      <section className="interview-card">
        <div className="section-head">
          <div>
            <p className="section-kicker">Interview Mentor</p>
            <h2>Practice One Answer</h2>
          </div>
        </div>
        <p className="prompt-box">{interviewPrompt}</p>
        <form className="interview-form" onSubmit={handleInterviewSubmit}>
          <textarea
            rows={5}
            placeholder="Paste your interview answer here for feedback on clarity, technical depth, and impact..."
            value={interviewAnswer}
            onChange={(event) => setInterviewAnswer(event.target.value)}
          />
          <button className="primary-button" type="submit" disabled={busy || !sessionId}>
            Review My Answer
          </button>
        </form>
        <div className="feedback-grid">
          {interviewFeedback ? (
            <>
              <div className="score-band">
                <div className="score-pill">
                  <strong>Clarity</strong>
                  <div>{interviewFeedback.clarity}/10</div>
                </div>
                <div className="score-pill">
                  <strong>Technical Depth</strong>
                  <div>{interviewFeedback.technicalDepth}/10</div>
                </div>
                <div className="score-pill">
                  <strong>Overall</strong>
                  <div>{interviewFeedback.overall}/10</div>
                </div>
              </div>
              <div className="mini-card">
                <strong>What’s Working</strong>
                <span>{interviewFeedback.strengths.join(" ")}</span>
              </div>
              <div className="mini-card">
                <strong>How To Improve</strong>
                <span>{interviewFeedback.improvements.join(" ")}</span>
              </div>
            </>
          ) : (
            <div className="muted-text">No interview feedback yet.</div>
          )}
        </div>
      </section>
    </div>
  );
}
