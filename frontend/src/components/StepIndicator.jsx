import React from "react";

const STEPS = [
  { key: "upload", label: "1. Upload Docs" },
  { key: "analysis", label: "2. AI Analysis" },
  { key: "interview", label: "3. Voice Interview" },
  { key: "report", label: "4. Performance Report" },
];

export default function StepIndicator({ currentStep }) {
  const currentIdx = STEPS.findIndex((s) => s.key === currentStep);

  return (
    <nav className="stepper" aria-label="Interview progress">
      {STEPS.map((step, idx) => {
        const state = idx < currentIdx ? "done" : idx === currentIdx ? "active" : "upcoming";
        return (
          <div key={step.key} className={`step-item ${state}`}>
            <span className="step-dot">{idx < currentIdx ? "✓" : idx + 1}</span>
            <span className="step-label">{step.label}</span>
          </div>
        );
      })}
    </nav>
  );
}
