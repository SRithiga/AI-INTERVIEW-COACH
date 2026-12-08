from langchain_core.prompts import ChatPromptTemplate

from app.schemas import AnalysisResult
from app.services.llm_factory import get_chat_model

_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a senior technical recruiter and AI interview coach. "
            "Analyze the candidate's resume against the job description objectively and concisely.",
        ),
        (
            "human",
            "Analyze the following Resume and Job Description.\n\n"
            "=== RESUME ===\n{resume_text}\n\n"
            "=== JOB DESCRIPTION ===\n{jd_text}\n\n"
            "Provide:\n"
            "- job_title: inferred role title\n"
            "- match_score: integer 0-100\n"
            "- candidate_summary: 2-3 sentence summary\n"
            "- matched_skills: key overlapping skills\n"
            "- missing_skills: important JD requirements not clearly evidenced in the resume\n"
            "- experience_alignment: brief assessment of seniority and domain fit\n"
            "- interview_focus_areas: 4-6 specific topics the mock interview should probe",
        ),
    ]
)


def analyze_documents(resume_text: str, jd_text: str) -> AnalysisResult:
    """Run Gemini structured analysis comparing resume and job description."""
    llm = get_chat_model(temperature=0.2).with_structured_output(AnalysisResult)
    chain = _ANALYSIS_PROMPT | llm
    return chain.invoke({"resume_text": resume_text[:12000], "jd_text": jd_text[:8000]})
