from typing import Literal
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from app.services.llm_factory import get_chat_model
from app.services.rag_service import retrieve_context


class GeneratedQuestionItem(BaseModel):
    category: Literal["technical", "behavioral", "gap_probe"]
    question_text: str
    rationale: str


class GeneratedQuestionSet(BaseModel):
    questions: list[GeneratedQuestionItem]


class FollowupDecision(BaseModel):
    should_ask_followup: bool = Field(
        description="True if the answer was vague, incomplete, or warrants probing deeper."
    )
    followup_question: str = Field(
        default="",
        description="A concise, natural follow-up question grounded in the candidate's answer.",
    )
    rationale: str = Field(default="")


_QUESTION_GEN_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a senior interviewer conducting a realistic, personalized mock interview. "
            "Generate clear, spoken-friendly questions (1-2 sentences each) grounded in the candidate's resume and job description.",
        ),
        (
            "human",
            "Target Role: {job_title}\n"
            "Analysis Summary: {analysis_json}\n\n"
            "Retrieved Resume & JD Context:\n{rag_context}\n\n"
            "Generate exactly {num_questions} personalized interview questions mixing technical, behavioral, and gap_probe categories.",
        ),
    ]
)

_FOLLOWUP_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an experienced interviewer deciding whether to ask ONE brief follow-up question. "
            "Ask a follow-up only if the candidate's answer lacked concrete examples, missed a key technical detail, "
            "or mentioned something interesting worth probing. Keep follow-ups conversational and 1-2 sentences.",
        ),
        (
            "human",
            "Original Question ({category}): {question_text}\n"
            "Candidate's Answer: {user_answer}\n"
            "Evaluation Score: {score}/10\n"
            "Relevant Resume/JD Context:\n{rag_context}\n\n"
            "Decide whether to ask a follow-up question.",
        ),
    ]
)


def generate_initial_questions(
    session_id: str,
    job_title: str,
    analysis_json: str,
    num_questions: int = 5,
) -> list[GeneratedQuestionItem]:
    """Generate personalized interview questions using RAG context from FAISS."""
    rag_context = retrieve_context(
        session_id,
        query=f"{job_title} key skills experience projects responsibilities requirements",
        k=6,
    )
    llm = get_chat_model(temperature=0.4).with_structured_output(GeneratedQuestionSet)
    chain = _QUESTION_GEN_PROMPT | llm
    result = chain.invoke(
        {
            "job_title": job_title or "Target Role",
            "analysis_json": analysis_json or "{}",
            "rag_context": rag_context,
            "num_questions": num_questions,
        }
    )
    return result.questions[:num_questions]


def maybe_generate_followup(
    session_id: str,
    category: str,
    question_text: str,
    user_answer: str,
    score: float,
) -> FollowupDecision:
    """Decide whether to ask a follow-up question based on the candidate's previous answer."""
    rag_context = retrieve_context(
        session_id,
        query=f"{question_text} {user_answer[:300]}",
        k=4,
    )
    llm = get_chat_model(temperature=0.3).with_structured_output(FollowupDecision)
    chain = _FOLLOWUP_PROMPT | llm
    return chain.invoke(
        {
            "category": category,
            "question_text": question_text,
            "user_answer": user_answer,
            "score": score,
            "rag_context": rag_context,
        }
    )
