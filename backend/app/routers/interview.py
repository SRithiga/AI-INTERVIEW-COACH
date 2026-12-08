from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import InterviewQuestion, InterviewSession, InterviewTurn
from app.schemas import (
    QuestionOut,
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.services.evaluation_service import evaluate_answer
from app.services.interview_service import generate_initial_questions, maybe_generate_followup

router = APIRouter(prefix="/api/interview", tags=["interview"])


def _to_question_out(q: InterviewQuestion) -> QuestionOut:
    return QuestionOut(
        id=q.id,
        order_index=q.order_index,
        category=q.category,
        question_text=q.question_text,
        rationale=q.rationale,
        is_followup=q.is_followup,
        parent_question_id=q.parent_question_id,
    )


@router.post("/{session_id}/start", response_model=StartInterviewResponse)
def start_interview(
    session_id: str,
    payload: StartInterviewRequest = StartInterviewRequest(),
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    if not session.questions:
        try:
            generated = generate_initial_questions(
                session_id=session_id,
                job_title=session.job_title or "Target Role",
                analysis_json=session.analysis_json or "{}",
                num_questions=payload.num_questions,
            )
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to generate questions: {exc}") from exc

        for idx, item in enumerate(generated):
            db.add(
                InterviewQuestion(
                    session_id=session_id,
                    order_index=idx * 10,
                    category=item.category,
                    question_text=item.question_text,
                    rationale=item.rationale,
                    is_followup=False,
                )
            )
        session.status = "in_progress"
        db.commit()
        db.refresh(session)

    ordered_questions = sorted(session.questions, key=lambda q: q.order_index)
    next_unanswered = next((q for q in ordered_questions if q.turn is None), ordered_questions[0])

    return StartInterviewResponse(
        session_id=session_id,
        status=session.status,
        total_questions=len(ordered_questions),
        current_question=_to_question_out(next_unanswered),
        questions=[_to_question_out(q) for q in ordered_questions],
    )


@router.post("/{session_id}/answer", response_model=SubmitAnswerResponse)
def submit_answer(
    session_id: str,
    payload: SubmitAnswerRequest,
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    question = db.get(InterviewQuestion, payload.question_id)
    if not question or question.session_id != session_id:
        raise HTTPException(status_code=404, detail="Question not found for this session.")

    if question.turn is not None:
        raise HTTPException(status_code=400, detail="This question has already been answered.")

    try:
        evaluation = evaluate_answer(
            session_id=session_id,
            category=question.category,
            question_text=question.question_text,
            user_answer=payload.answer_text,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Answer evaluation failed: {exc}") from exc

    turn = InterviewTurn(
        question_id=question.id,
        user_answer=payload.answer_text.strip(),
        score=evaluation.score,
        feedback_json=evaluation.model_dump_json(),
    )
    db.add(turn)

    followup_question_obj: InterviewQuestion | None = None
    # Ask at most one follow-up per base question
    if not question.is_followup:
        try:
            decision = maybe_generate_followup(
                session_id=session_id,
                category=question.category,
                question_text=question.question_text,
                user_answer=payload.answer_text,
                score=evaluation.score,
            )
            if decision.should_ask_followup and decision.followup_question.strip():
                followup_question_obj = InterviewQuestion(
                    session_id=session_id,
                    order_index=question.order_index + 1,
                    category="followup",
                    question_text=decision.followup_question.strip(),
                    rationale=decision.rationale,
                    is_followup=True,
                    parent_question_id=question.id,
                )
                db.add(followup_question_obj)
        except Exception:
            # Follow-up generation is best-effort; do not fail the turn if it errors
            followup_question_obj = None

    db.commit()
    db.refresh(session)

    ordered_questions = sorted(session.questions, key=lambda q: q.order_index)
    next_q = next((q for q in ordered_questions if q.turn is None), None)
    interview_completed = next_q is None

    if interview_completed:
        session.status = "completed"
        db.commit()

    return SubmitAnswerResponse(
        session_id=session_id,
        question_id=question.id,
        evaluation=evaluation,
        followup_asked=followup_question_obj is not None,
        next_question=_to_question_out(next_q) if next_q else None,
        interview_completed=interview_completed,
    )
