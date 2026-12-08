const API_BASE = import.meta.env.VITE_API_URL ? import.meta.env.VITE_API_URL + "/api" : "/api";

async function handleResponse(res) {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data?.detail) message = data.detail;
    } catch {
      // ignore parse errors
    }
    throw new Error(message);
  }
  return res.json();
}

export async function uploadDocuments({ resumeFile, jdText, jdFile }) {
  const formData = new FormData();
  formData.append("resume_file", resumeFile);
  if (jdText && jdText.trim()) {
    formData.append("jd_text", jdText.trim());
  }
  if (jdFile) {
    formData.append("jd_file", jdFile);
  }

  const res = await fetch(`${API_BASE}/documents/upload`, {
    method: "POST",
    body: formData,
  });
  return handleResponse(res);
}

export async function analyzeDocuments(sessionId) {
  const res = await fetch(`${API_BASE}/documents/${sessionId}/analyze`, {
    method: "POST",
  });
  return handleResponse(res);
}

export async function startInterview(sessionId, numQuestions = 5) {
  const res = await fetch(`${API_BASE}/interview/${sessionId}/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ num_questions: numQuestions }),
  });
  return handleResponse(res);
}

export async function submitAnswer(sessionId, questionId, answerText) {
  const res = await fetch(`${API_BASE}/interview/${sessionId}/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question_id: questionId,
      answer_text: answerText,
    }),
  });
  return handleResponse(res);
}

export async function fetchPerformanceReport(sessionId) {
  const res = await fetch(`${API_BASE}/reports/${sessionId}`);
  return handleResponse(res);
}
