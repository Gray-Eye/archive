from pydantic import BaseModel, Field

from src.models.base import OllamaClient


class JobPosting(BaseModel):
    title: str = Field(default="", description="Job title")
    company: str = Field(default="", description="Company name")
    location: str = Field(default="", description="Job location")
    salary_min: float | None = Field(default=None, description="Minimum salary")
    salary_max: float | None = Field(default=None, description="Maximum salary")
    required_skills: list[str] = Field(default_factory=list, description="List of required skills")
    seniority: str = Field(default="", description="Seniority level (junior/mid/senior/lead)")
    employment_type: str = Field(default="", description="Employment type (full-time/part-time/contract)")


EXTRACTION_PROMPT = """Extract the following fields from this job posting. Return ONLY valid JSON with no additional text.

Fields to extract:
- title: job title
- company: company name
- location: job location
- salary_min: minimum salary (number, or null if not specified)
- salary_max: maximum salary (number, or null if not specified)
- required_skills: list of required skills/proficiencies
- seniority: seniority level (junior/mid/senior/lead, or empty string)
- employment_type: employment type (full-time/part-time/contract, or empty string)

Job posting:
{text}

JSON:"""


def extract_job_posting(
    text: str,
    client: OllamaClient,
    model: str = "phi3",
    temperature_first: float = 0.3,
    temperature_retry: float = 0.7,
) -> JobPosting:
    prompt = EXTRACTION_PROMPT.format(text=text.strip())
    try:
        raw = client.generate(prompt=prompt, model=model, temperature=temperature_first, max_tokens=1024)
        return _parse_response(raw)
    except Exception:
        try:
            raw = client.generate(prompt=prompt, model=model, temperature=temperature_retry, max_tokens=1024)
            return _parse_response(raw)
        except Exception:
            return JobPosting()


def _parse_response(raw: str) -> JobPosting:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if "```" in cleaned:
            cleaned = cleaned.rsplit("```", 1)[0]
    cleaned = cleaned.strip()
    import json
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return JobPosting()
    return JobPosting.model_validate(data)
