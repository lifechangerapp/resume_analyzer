from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import json
import re


def analyze_resume(vector_store, llm):
    """
    Analyze a resume using the provided vector store and LLM.
    Returns a dictionary with the analysis results.
    """
    # Retrieve a broad set of chunks to capture the entire resume context
    retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 10,
            "fetch_k": 20,
            "lambda_mult": 0.5
        }
    )
    # Use a query that is likely to match many parts of the resume
    query = "resume curriculum vitae experience education skills work"
    docs = retriever.invoke(query)

    # Build context from the retrieved documents
    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    # Define the prompt for resume analysis
    analysis_prompt = """
You are an expert HR recruiter with years of experience in technical hiring.
Analyze the following resume text and provide a detailed, constructive analysis.

Return ONLY a valid JSON object with the following keys:
- "professional_summary": a 2-3 sentence summary of the candidate's professional background.
- "candidate_strengths": a list of strings, each representing a key strength.
- "weaknesses": a list of strings, each representing a potential weakness or area for improvement.
- "technical_skills": a list of strings, each representing a technical skill (e.g., programming languages, tools, frameworks).
- "soft_skills": a list of strings, each representing a soft skill (e.g., communication, leadership, teamwork).
- "missing_skills": a list of strings, each representing a skill that is commonly required for the candidate's target role but missing from the resume.
- "ats_compatibility_score": an integer from 0 to 100 representing how well the resume is likely to pass through an Applicant Tracking System (ATS). Consider formatting, keywords, section headers, etc.
- "suggested_improvements": a list of strings, each representing a specific actionable suggestion to improve the resume.
- "recommended_job_roles": a list of strings, each representing a job title or role that the candidate is well-suited for.
- "interview_questions": a list of strings, each representing a potential interview question based on the resume.
- "overall_resume_rating": an integer from 0 to 100 representing the overall quality and effectiveness of the resume.

If information for any field is not present in the resume, use an empty list for list fields, null for string fields, and 0 for score fields.
Do not invent information that is not in the resume.
Base your analysis solely on the provided resume text.

Resume Text:
{context}

JSON Response:
"""

    prompt = ChatPromptTemplate.from_template(analysis_prompt)

    chain = prompt | llm

    response = chain.invoke(
        {
            "context": context,
        }
    )
    # Extract the string content from the AIMessage
    response_text = response.content

    # Try to parse the JSON from the response
    # Sometimes the model might add extra text before or after the JSON.
    # We'll try to extract a JSON object.
    def extract_json(text):
        # Look for the first '{' and last '}' to extract a JSON object
        try:
            start = text.index('{')
            end = text.rindex('}') + 1
            json_str = text[start:end]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            return None

    result = extract_json(response_text)
    if result is None:
        # If JSON parsing fails, return a default structure with a note
        return {
            "error": "Failed to parse analysis as JSON. Raw response: " + response_text,
            "professional_summary": None,
            "candidate_strengths": [],
            "weaknesses": [],
            "technical_skills": [],
            "soft_skills": [],
            "missing_skills": [],
            "ats_compatibility_score": 0,
            "suggested_improvements": [],
            "recommended_job_roles": [],
            "interview_questions": [],
            "overall_resume_rating": 0
        }

    # Ensure all expected keys are present, provide defaults if missing
    expected_keys = {
        "professional_summary": None,
        "candidate_strengths": [],
        "weaknesses": [],
        "technical_skills": [],
        "soft_skills": [],
        "missing_skills": [],
        "ats_compatibility_score": 0,
        "suggested_improvements": [],
        "recommended_job_roles": [],
        "interview_questions": [],
        "overall_resume_rating": 0
    }
    for key, default in expected_keys.items():
        result.setdefault(key, default)

    return result