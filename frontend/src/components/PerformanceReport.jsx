import React from "react";
import { Award, RotateCcw, ThumbsUp, TrendingUp } from "lucide-react";

export default function PerformanceReport({ report, onRestart }) {
  return (
    <div className="card">
      <div className="analysis-top">
        <div>
          <span className="badge">
            <Award size={14} /> {report.readiness_level}
          </span>
          <h2>Performance Report{report.job_title ? ` — ${report.job_title}` : ""}</h2>
          <p className="muted">{report.summary}</p>
        </div>
        <div className="score-ring">
          <span className="score-value">{report.overall_score.toFixed(1)}</span>
          <span className="score-label">out of 10</span>
        </div>
      </div>

      <div className="category-grid">
        {report.category_scores.map((item) => (
          <div key={item.category} className="panel">
            <div className="cat-row">
              <span>{item.category}</span>
              <strong>{item.score.toFixed(1)}/10</strong>
            </div>
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${Math.min(100, item.score * 10)}%` }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="grid-2">
        <div className="panel">
          <h3>
            <ThumbsUp size={18} className="icon-green" /> Key Strengths
          </h3>
          <ul className="focus-list">
            {report.strengths.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ul>
        </div>
        <div className="panel">
          <h3>
            <TrendingUp size={18} className="icon-amber" /> Areas to Improve
          </h3>
          <ul className="focus-list">
            {report.improvements.map((imp) => (
              <li key={imp}>{imp}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="reviews-section">
        <h3>Question-by-Question Breakdown</h3>
        {report.question_reviews.map((rev, idx) => (
          <div key={rev.question_id} className="panel review-item">
            <div className="cat-row">
              <span className="badge">
                Q{idx + 1} · {rev.is_followup ? "Follow-up" : rev.category}
              </span>
              <strong>{rev.score.toFixed(1)}/10</strong>
            </div>
            <p className="review-question">{rev.question_text}</p>
            <p className="review-answer">
              <strong>Your Answer:</strong> {rev.user_answer}
            </p>
            <p className="muted">{rev.concise_feedback}</p>
          </div>
        ))}
      </div>

      <div className="actions-end">
        <button className="btn primary" onClick={onRestart}>
          <RotateCcw size={18} /> Start New Mock Interview
        </button>
      </div>
    </div>
  );
}
