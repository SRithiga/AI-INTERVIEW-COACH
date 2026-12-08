import React, { useState } from "react";
import {
  analyzeDocuments,
  fetchPerformanceReport,
  startInterview,
  submitAnswer,
  uploadDocuments,
} from "./api/client";
import StepIndicator from "./components/StepIndicator";
import DocumentUpload from "./components/DocumentUpload";
import AnalysisView from "./components/AnalysisView";
import InterviewRoom from "./components/InterviewRoom";
import PerformanceReport from "./components/PerformanceReport";

export default function App() {
  const [step, setStep] = useState("upload");
  const [sessionId, setSessionId] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [totalQuestions, setTotalQuestions] = useState(5);
  const [lastEvaluation, setLastEvaluation] = useState(null);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleUploadAndAnalyze = async ({ resumeFile, jdText, jdFile }) => {
    setLoading(true);
    setError("");
    try {
      const uploadRes = await uploadDocuments({ resumeFile, jdText, jdFile });
      setSessionId(uploadRes.session_id);
      const analysisRes = await analyzeDocuments(uploadRes.session_id);
      setAnalysis(analysisRes.analysis);
      setStep("analysis");
    } catch (err) {
      setError(err.message || "Failed to upload and analyze documents.");
    } finally {
      setLoading(false);
    }
  };

  const handleStartInterview = async (numQuestions) => {
    setLoading(true);
    setError("");
    try {
      const res = await startInterview(sessionId, numQuestions);
      setCurrentQuestion(res.current_question);
      setQuestionNumber(1);
      setTotalQuestions(res.total_questions);
      setLastEvaluation(null);
      setStep("interview");
    } catch (err) {
      setError(err.message || "Failed to start interview.");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitAnswer = async (questionId, answerText) => {
    setLoading(true);
    setError("");
    try {
      const res = await submitAnswer(sessionId, questionId, answerText);
      setLastEvaluation(res.evaluation);

      if (res.interview_completed) {
        const rep = await fetchPerformanceReport(sessionId);
        setReport(rep);
        setStep("report");
      } else {
        setCurrentQuestion(res.next_question);
        setQuestionNumber((prev) => prev + 1);
        if (res.followup_asked) {
          setTotalQuestions((prev) => prev + 1);
        }
      }
    } catch (err) {
      setError(err.message || "Failed to submit answer.");
    } finally {
      setLoading(false);
    }
  };

  const handleRestart = () => {
    setStep("upload");
    setSessionId(null);
    setAnalysis(null);
    setCurrentQuestion(null);
    setQuestionNumber(1);
    setTotalQuestions(5);
    setLastEvaluation(null);
    setReport(null);
    setError("");
  };

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>AI Interview Coach</h1>
        <p className="muted">
          Resume & JD RAG Analysis · Personalized Questions · Voice Mock Interview · Performance Report
        </p>
      </header>

      <StepIndicator currentStep={step} />

      <main className="app-main">
        {step === "upload" && (
          <DocumentUpload
            onSubmit={handleUploadAndAnalyze}
            isLoading={loading}
            error={error}
          />
        )}

        {step === "analysis" && analysis && (
          <AnalysisView
            analysis={analysis}
            onStartInterview={handleStartInterview}
            isLoading={loading}
            error={error}
          />
        )}

        {step === "interview" && currentQuestion && (
          <InterviewRoom
            currentQuestion={currentQuestion}
            questionNumber={questionNumber}
            totalQuestions={totalQuestions}
            lastEvaluation={lastEvaluation}
            onSubmitAnswer={handleSubmitAnswer}
            isSubmitting={loading}
            error={error}
          />
        )}

        {step === "report" && report && (
          <PerformanceReport report={report} onRestart={handleRestart} />
        )}
      </main>
    </div>
  );
}
