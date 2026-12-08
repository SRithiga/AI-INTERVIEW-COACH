import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import InterviewSession, PerformanceReport
from app.schemas import AnswerFeedback, CategoryScore, PerformanceReportOut, QuestionReview
from app.services.evaluation_service import generate_performance_report

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{session_id}", response_model=PerformanceReportOut)
def get_performance_report(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    ordered_questions = sorted(session.questions, key=lambda q: q.order_index)
    answered_questions = [q for q in ordered_questions if q.turn is not None]
    if not answered_questions:
        raise HTTPException(status_code=400, detail="No answered questions found for this session.")

    question_reviews: list[QuestionReview] = []
    transcript_lines: list[str] = []

    for q in answered_questions:
        turn = q.turn
        feedback = AnswerFeedback.model_validate_json(turn.feedback_json)
        question_reviews.append(
            QuestionReview(
                question_id=q.id,
                category=q.category,
                question_text=q.question_text,
                is_followup=q.is_followup,
                user_answer=turn.user_answer,
                score=feedback.score,
                strengths=feedback.strengths,
                improvements=feedback.improvements,
                concise_feedback=feedback.concise_feedback,
            )
        )
        transcript_lines.append(
            f"Q ({q.category}): {q.question_text}\n"
            f"A: {turn.user_answer}\n"
            f"Score: {feedback.score}/10 | Feedback: {feedback.concise_feedback}"
        )

    if session.report is None:
        try:
            synthesis = generate_performance_report(
                job_title=session.job_title or "Target Role",
                analysis_json=session.analysis_json or "{}",
                transcript="\n\n".join(transcript_lines),
            )
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to generate report: {exc}") from exc

        report_record = PerformanceReport(
            session_id=session_id,
            overall_score=synthesis.overall_score,
            readiness_level=synthesis.readiness_level,
            summary=synthesis.summary,
            category_scores_json=json.dumps([c.model_dump() for c in synthesis.category_scores]),
            strengths_json=json.dumps(synthesis.strengths),
            improvements_json=json.dumps(synthesis.improvements),
        )
        db.add(report_record)
        session.status = "completed"
        db.commit()
        db.refresh(session)

    rep = session.report
    return PerformanceReportOut(
        session_id=session_id,
        job_title=session.job_title,
        overall_score=rep.overall_score,
        readiness_level=rep.readiness_level,
        summary=rep.summary,
        category_scores=[CategoryScore(**c) for c in json.loads(rep.category_scores_json)],
        strengths=json.loads(rep.strengths_json),
        improvements=json.loads(rep.improvements_json),
        question_reviews=question_reviews,
    )
