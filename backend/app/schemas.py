from typing import Literal
from pydantic import BaseModel, Field


class AnalysisResult(BaseModel):
    job_title: str = Field(description="Inferred job title from the job description")
    match_score: int = Field(ge=0, le=100, description="Overall resume-to-JD match percentage")
    candidate_summary: str = Field(description="Brief summary of the candidate profile")
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    experience_alignment: str = Field(description="Assessment of experience alignment")
    interview_focus_areas: list[str] = Field(default_factory=list)


class UploadDocumentsResponse(BaseModel):
    session_id: str
    status: str
    resume_chars: int
    jd_chars: int
    chunks_indexed: int


class AnalyzeResponse(BaseModel):
    session_id: str
    status: str
    analysis: AnalysisResult


class QuestionOut(BaseModel):
    id: int
    order_index: int
    category: str
    question_text: str
    rationale: str | None = None
    is_followup: bool = False
    parent_question_id: int | None = None


class StartInterviewRequest(BaseModel):
    num_questions: int = Field(default=5, ge=3, le=10)


class StartInterviewResponse(BaseModel):
    session_id: str
    status: str
    total_questions: int
    current_question: QuestionOut
    questions: list[QuestionOut]


class AnswerFeedback(BaseModel):
    score: float = Field(ge=0, le=10)
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    concise_feedback: str


class SubmitAnswerRequest(BaseModel):
    question_id: int
    answer_text: str = Field(min_length=1)


class SubmitAnswerResponse(BaseModel):
    session_id: str
    question_id: int
    evaluation: AnswerFeedback
    followup_asked: bool
    next_question: QuestionOut | None = None
    interview_completed: bool


class QuestionReview(BaseModel):
    question_id: int
    category: str
    question_text: str
    is_followup: bool
    user_answer: str
    score: float
    strengths: list[str]
    improvements: list[str]
    concise_feedback: str


class CategoryScore(BaseModel):
    category: Literal["Technical Depth", "Problem Solving", "Communication", "Role Alignment"]
    score: float = Field(ge=0, le=10)


class PerformanceReportOut(BaseModel):
    session_id: str
    job_title: str | None
    overall_score: float
    readiness_level: str
    summary: str
    category_scores: list[CategoryScore]
    strengths: list[str]
    improvements: list[str]
    question_reviews: list[QuestionReview]
