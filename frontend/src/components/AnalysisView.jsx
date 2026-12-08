import React, { useState } from "react";
import { CheckCircle2, AlertTriangle, Play, Target } from "lucide-react";

export default function AnalysisView({ analysis, onStartInterview, isLoading, error }) {
  const [numQuestions, setNumQuestions] = useState(5);

  return (
    <div className="card">
      <div className="analysis-top">
        <div>
          <span className="badge">AI Fit Analysis</span>
          <h2>{analysis.job_title}</h2>
          <p className="muted">{analysis.candidate_summary}</p>
        </div>
        <div className="score-ring">
          <span className="score-value">{analysis.match_score}%</span>
          <span className="score-label">Match</span>
        </div>
      </div>

      <div className="grid-2">
        <div className="panel">
          <h3>
            <CheckCircle2 size={18} className="icon-green" /> Matched Skills
          </h3>
          <div className="chip-list">
            {analysis.matched_skills.map((skill) => (
              <span key={skill} className="chip chip-green">
                {skill}
              </span>
            ))}
          </div>
        </div>

        <div className="panel">
          <h3>
            <AlertTriangle size={18} className="icon-amber" /> Gaps to Address
          </h3>
          <div className="chip-list">
            {analysis.missing_skills.length > 0 ? (
              analysis.missing_skills.map((skill) => (
                <span key={skill} className="chip chip-amber">
                  {skill}
                </span>
              ))
            ) : (
              <span className="muted">No major skill gaps detected.</span>
            )}
          </div>
        </div>
      </div>

      <div className="panel">
        <h3>
          <Target size={18} /> Experience Alignment & Interview Focus
        </h3>
        <p>{analysis.experience_alignment}</p>
        <ul className="focus-list">
          {analysis.interview_focus_areas.map((area) => (
            <li key={area}>{area}</li>
          ))}
        </ul>
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="actions-between">
        <label className="inline-control">
          <span>Questions:</span>
          <select value={numQuestions} onChange={(e) => setNumQuestions(Number(e.target.value))}>
            <option value={3}>3 Questions (Quick)</option>
            <option value={5}>5 Questions (Standard)</option>
            <option value={7}>7 Questions (Deep Dive)</option>
          </select>
        </label>

        <button className="btn primary" onClick={() => onStartInterview(numQuestions)} disabled={isLoading}>
          <Play size={18} />
          {isLoading ? "Generating Questions..." : "Start Voice Mock Interview"}
        </button>
      </div>
    </div>
  );
}
