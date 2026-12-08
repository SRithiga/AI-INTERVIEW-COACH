from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from app.schemas import AnswerFeedback, CategoryScore
from app.services.llm_factory import get_chat_model
from app.services.rag_service import retrieve_context


class ReportSynthesis(BaseModel):
    overall_score: float = Field(ge=0, le=10)
    readiness_level: str = Field(description="e.g. Strong Fit, Interview Ready, Needs Practice, Early Stage")
    summary: str
    category_scores: list[CategoryScore]
    strengths: list[str]
    improvements: list[str]


_ANSWER_EVAL_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an objective interview evaluator. Score the candidate's answer from 0 to 10 "
            "based on clarity, depth, concrete evidence, and alignment with the job requirements.",
        ),
        (
            "human",
            "Question ({category}): {question_text}\n"
            "Candidate Answer: {user_answer}\n\n"
            "Relevant Resume & JD Context:\n{rag_context}\n\n"
            "Return score (0-10), 1-3 strengths, 1-3 improvements, and concise_feedback (2 sentences max).",
        ),
    ]
)

_REPORT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a senior hiring manager synthesizing a mock interview performance report. "
            "Be constructive, specific, and grounded in the candidate's actual answers.",
        ),
        (
            "human",
            "Target Role: {job_title}\n"
            "Resume/JD Analysis: {analysis_json}\n\n"
            "Interview Transcript & Per-Question Evaluations:\n{transcript}\n\n"
            "Provide:\n"
            "- overall_score (0-10)\n"
            "- readiness_level\n"
            "- summary (3-4 sentences)\n"
            "- category_scores for: Technical Depth, Problem Solving, Communication, Role Alignment\n"
            "- strengths (3-5 bullet points)\n"
            "- improvements (3-5 actionable bullet points)",
        ),
    ]
)


def evaluate_answer(
    session_id: str,
    category: str,
    question_text: str,
    user_answer: str,
) -> AnswerFeedback:
    """Evaluate a single interview answer with RAG context."""
    rag_context = retrieve_context(
        session_id,
        query=f"{question_text} {user_answer[:300]}",
        k=4,
    )
    llm = get_chat_model(temperature=0.2).with_structured_output(AnswerFeedback)
    chain = _ANSWER_EVAL_PROMPT | llm
    return chain.invoke(
        {
            "category": category,
            "question_text": question_text,
            "user_answer": user_answer,
            "rag_context": rag_context,
        }
    )


def generate_performance_report(
    job_title: str,
    analysis_json: str,
    transcript: str,
) -> ReportSynthesis:
    """Synthesize the full interview transcript into a structured performance report."""
    llm = get_chat_model(temperature=0.2).with_structured_output(ReportSynthesis)
    chain = _REPORT_PROMPT | llm
    return chain.invoke(
        {
            "job_title": job_title or "Target Role",
            "analysis_json": analysis_json or "{}",
            "transcript": transcript,
        }
    )
