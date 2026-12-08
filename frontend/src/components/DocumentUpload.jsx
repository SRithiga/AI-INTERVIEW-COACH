import React, { useState } from "react";
import { FileText, Upload, Sparkles } from "lucide-react";

export default function DocumentUpload({ onSubmit, isLoading, error }) {
  const [resumeFile, setResumeFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [jdFile, setJdFile] = useState(null);

  const handleFormSubmit = (e) => {
    e.preventDefault();
    if (!resumeFile) return;
    onSubmit({ resumeFile, jdText, jdFile });
  };

  return (
    <form className="card" onSubmit={handleFormSubmit}>
      <div className="card-header">
        <h2>Upload Resume & Job Description</h2>
        <p className="muted">
          Upload your PDF resume and paste or upload the target Job Description. Our RAG pipeline will index both
          documents for personalized interview coaching.
        </p>
      </div>

      <div className="grid-2">
        <div className="field">
          <label className="label" htmlFor="resume-input">
            Resume (PDF) *
          </label>
          <label className="dropzone" htmlFor="resume-input">
            <Upload size={24} />
            <span>{resumeFile ? resumeFile.name : "Click to select PDF resume"}</span>
            <input
              id="resume-input"
              type="file"
              accept=".pdf,application/pdf"
              onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
              hidden
            />
          </label>
        </div>

        <div className="field">
          <label className="label" htmlFor="jd-file-input">
            Optional JD File (.txt or .pdf)
          </label>
          <label className="dropzone" htmlFor="jd-file-input">
            <FileText size={24} />
            <span>{jdFile ? jdFile.name : "Upload JD file (or paste below)"}</span>
            <input
              id="jd-file-input"
              type="file"
              accept=".txt,.pdf,text/plain,application/pdf"
              onChange={(e) => setJdFile(e.target.files?.[0] || null)}
              hidden
            />
          </label>
        </div>
      </div>

      <div className="field">
        <label className="label" htmlFor="jd-textarea">
          Paste Job Description
        </label>
        <textarea
          id="jd-textarea"
          rows={7}
          placeholder="Paste the full job description here..."
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
        />
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="actions-end">
        <button
          type="submit"
          className="btn primary"
          disabled={isLoading || !resumeFile || (!jdText.trim() && !jdFile)}
        >
          <Sparkles size={18} />
          {isLoading ? "Indexing & Analyzing..." : "Analyze Resume & JD"}
        </button>
      </div>
    </form>
  );
}
