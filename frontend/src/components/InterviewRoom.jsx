import React, { useEffect, useState } from "react";
import { Mic, MicOff, Volume2, VolumeX, Send, MessageSquare } from "lucide-react";
import { useVoiceInterview } from "../hooks/useVoiceInterview";

export default function InterviewRoom({
  currentQuestion,
  questionNumber,
  totalQuestions,
  lastEvaluation,
  onSubmitAnswer,
  isSubmitting,
  error,
}) {
  const {
    sttSupported,
    ttsSupported,
    isListening,
    isSpeaking,
    transcript,
    setTranscript,
    interimTranscript,
    voiceError,
    speak,
    stopSpeaking,
    startListening,
    stopListening,
    resetTranscript,
  } = useVoiceInterview();

  const [autoSpeak, setAutoSpeak] = useState(true);

  useEffect(() => {
    resetTranscript();
    if (autoSpeak && currentQuestion?.question_text) {
      speak(currentQuestion.question_text);
    }
  }, [currentQuestion?.id, autoSpeak, speak, resetTranscript]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (isListening) stopListening();
    stopSpeaking();
    const combined = `${transcript} ${interimTranscript}`.trim();
    if (!combined) return;
    onSubmitAnswer(currentQuestion.id, combined);
  };

  return (
    <div className="card">
      <div className="interview-header">
        <div>
          <span className="badge">
            {currentQuestion.is_followup ? "Follow-up Question" : currentQuestion.category.toUpperCase()}
          </span>
          <span className="muted ml-2">
            Question {questionNumber} of {totalQuestions}
          </span>
        </div>

        <div className="voice-toggles">
          {ttsSupported && (
            <>
              <button
                type="button"
                className="btn ghost"
                onClick={() =>
                  isSpeaking ? stopSpeaking() : speak(currentQuestion.question_text)
                }
              >
                {isSpeaking ? <VolumeX size={16} /> : <Volume2 size={16} />}
                {isSpeaking ? "Stop Audio" : "Replay Question"}
              </button>
              <label className="checkbox-inline">
                <input
                  type="checkbox"
                  checked={autoSpeak}
                  onChange={(e) => setAutoSpeak(e.target.checked)}
                />
                Auto-read
              </label>
            </>
          )}
        </div>
      </div>

      <div className="question-box">
        <p className="question-text">{currentQuestion.question_text}</p>
        {currentQuestion.rationale && (
          <p className="muted small">Focus: {currentQuestion.rationale}</p>
        )}
      </div>

      {lastEvaluation && (
        <div className="feedback-banner">
          <strong>Previous Answer Score: {lastEvaluation.score}/10</strong>
          <p>{lastEvaluation.concise_feedback}</p>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="voice-controls">
          {sttSupported ? (
            <button
              type="button"
              className={`btn ${isListening ? "danger" : "secondary"}`}
              onClick={isListening ? stopListening : startListening}
              disabled={isSubmitting}
            >
              {isListening ? <MicOff size={18} /> : <Mic size={18} />}
              {isListening ? "Stop Recording" : "Start Voice Answer"}
            </button>
          ) : (
            <span className="muted small">
              Voice input unavailable in this browser — type your response below.
            </span>
          )}
          {isListening && <span className="pulse-dot">Listening...</span>}
        </div>

        {voiceError && <div className="alert warn">{voiceError}</div>}

        <div className="field">
          <label className="label" htmlFor="answer-transcript">
            <MessageSquare size={15} /> Your Answer (editable transcript)
          </label>
          <textarea
            id="answer-transcript"
            rows={5}
            placeholder="Speak using the microphone button above, or type your answer here..."
            value={interimTranscript ? `${transcript} ${interimTranscript}`.trim() : transcript}
            onChange={(e) => setTranscript(e.target.value)}
            disabled={isSubmitting}
          />
        </div>

        {error && <div className="alert error">{error}</div>}

        <div className="actions-end">
          <button
            type="submit"
            className="btn primary"
            disabled={isSubmitting || !`${transcript} ${interimTranscript}`.trim()}
          >
            <Send size={18} />
            {isSubmitting ? "Evaluating Answer..." : "Submit Answer"}
          </button>
        </div>
      </form>
    </div>
  );
}
