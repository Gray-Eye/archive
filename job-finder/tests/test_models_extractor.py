import json

import pytest

from src.models.base import OllamaClient
from src.models.extractor import (
    EXTRACTION_PROMPT,
    JobPosting,
    _parse_response,
    extract_job_posting,
)


class TestJobPostingModel:
    def test_default_fields_empty(self):
        jp = JobPosting()
        assert jp.title == ""
        assert jp.company == ""
        assert jp.required_skills == []
        assert jp.salary_min is None

    def test_validates_fields(self):
        jp = JobPosting(
            title="Engineer",
            company="Acme",
            required_skills=["Python", "SQL"],
            salary_min=50000,
            salary_max=100000,
        )
        assert jp.title == "Engineer"
        assert jp.salary_min == 50000

    def test_extra_fields_ignored(self):
        jp = JobPosting.model_validate({"title": "Dev", "nonexistent": "value"})
        assert jp.title == "Dev"


class TestParseResponse:
    def test_parse_valid_json(self):
        data = {"title": "Engineer", "company": "Acme"}
        result = _parse_response(json.dumps(data))
        assert result.title == "Engineer"
        assert result.company == "Acme"

    def test_parse_json_with_code_fence(self):
        data = {"title": "Dev", "company": "Corp"}
        raw = f"```json\n{json.dumps(data)}\n```"
        result = _parse_response(raw)
        assert result.title == "Dev"
        assert result.company == "Corp"

    def test_parse_json_with_code_fence_no_lang(self):
        data = {"title": "Dev"}
        raw = f"```\n{json.dumps(data)}\n```"
        result = _parse_response(raw)
        assert result.title == "Dev"

    def test_parse_invalid_json_returns_empty(self):
        result = _parse_response("not json at all")
        assert isinstance(result, JobPosting)
        assert result.title == ""

    def test_parse_empty_returns_empty(self):
        result = _parse_response("")
        assert isinstance(result, JobPosting)
        assert result.title == ""


class TestExtractJobPosting:
    def test_uses_extraction_prompt(self, monkeypatch):
        captured = None
        def mock_generate(self, prompt, model, temperature, max_tokens):
            nonlocal captured
            captured = prompt
            return json.dumps({"title": "Engineer"})
        monkeypatch.setattr(OllamaClient, "generate", mock_generate)
        client = OllamaClient()
        result = extract_job_posting("We need an engineer", client=client)
        assert EXTRACTION_PROMPT.format(text="We need an engineer") in captured
        assert result.title == "Engineer"

    def test_retries_on_failure(self, monkeypatch):
        call_count = 0
        temperatures = []
        def mock_generate(self, prompt, model, temperature, max_tokens):
            nonlocal call_count, temperatures
            call_count += 1
            temperatures.append(temperature)
            if call_count == 1:
                raise Exception("First attempt failed")
            return json.dumps({"title": "Dev"})
        monkeypatch.setattr(OllamaClient, "generate", mock_generate)
        client = OllamaClient()
        result = extract_job_posting("Job posting text", client=client)
        assert result.title == "Dev"
        assert call_count == 2
        assert temperatures == [0.3, 0.7]

    def test_returns_empty_on_all_failures(self, monkeypatch):
        def mock_generate(self, prompt, model, temperature, max_tokens):
            raise Exception("Always fails")
        monkeypatch.setattr(OllamaClient, "generate", mock_generate)
        client = OllamaClient()
        result = extract_job_posting("Some text", client=client)
        assert isinstance(result, JobPosting)
        assert result.title == ""

    def test_extracts_all_fields(self, monkeypatch):
        def mock_generate(self, prompt, model, temperature, max_tokens):
            return json.dumps({
                "title": "Senior Python Engineer",
                "company": "Tech Corp",
                "location": "Remote",
                "salary_min": 80000,
                "salary_max": 120000,
                "required_skills": ["Python", "Django", "PostgreSQL"],
                "seniority": "senior",
                "employment_type": "full-time",
            })
        monkeypatch.setattr(OllamaClient, "generate", mock_generate)
        client = OllamaClient()
        result = extract_job_posting("Job text", client=client)
        assert result.title == "Senior Python Engineer"
        assert result.company == "Tech Corp"
        assert result.location == "Remote"
        assert result.salary_min == 80000
        assert result.salary_max == 120000
        assert "Python" in result.required_skills
        assert len(result.required_skills) == 3
        assert result.seniority == "senior"
        assert result.employment_type == "full-time"
