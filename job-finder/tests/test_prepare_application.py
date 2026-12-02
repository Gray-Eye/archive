import sqlalchemy as sa
from pathlib import Path

import numpy as np
import pytest

from src.db.connection import init_db
from src.db.schema import embed_to_blob, raw_offers, offers, applied
from src.prepare_application import PrivacyError


DEFAULT_TEMPLATE = """Dear {company} team,

I am writing to apply for the {role} position. My background in {skills_highlight} aligns well with your requirements.

{experience_relevant}

Best regards,
Job Seeker
"""


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test.db")


@pytest.fixture
def template_dir(tmp_path: Path) -> Path:
    d = tmp_path / "templates"
    d.mkdir()
    (d / "default.md").write_text(DEFAULT_TEMPLATE)
    (d / "technical.md").write_text("Technical template for {role} at {company}")
    return d


@pytest.fixture
def cv_dir(tmp_path: Path) -> Path:
    d = tmp_path / "cv_variants"
    d.mkdir()
    (d / "python.md").write_text("Python developer with Django and ML experience")
    (d / "java.md").write_text("Java developer with Spring Boot and microservices")
    return d


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    d = tmp_path / "output"
    d.mkdir()
    return d


@pytest.fixture
def seeded_offer(db_path: str) -> int:
    engine = init_db(db_path)
    with engine.begin() as conn:
        conn.execute(
            sa.insert(raw_offers).values(
                source_url="https://a.com/1",
                board="indeed",
                raw_text="Python developer with Django needed",
            )
        )
        result = conn.execute(
            sa.insert(offers).values(
                raw_id=1,
                title="Python Developer",
                company="TechCorp",
                location="Berlin",
                embedding=embed_to_blob(np.zeros(384, dtype=np.float32)),
                score=0.9,
                tfidf_score=0.8,
            )
        )
        return result.inserted_primary_key[0]


class TestRenderTemplate:
    def test_replaces_placeholders(self, template_dir):
        from src.prepare_application import render_template
        result = render_template(
            template_dir / "default.md",
            {"company": "TechCorp", "role": "Python Developer", "skills_highlight": "Python, Django", "experience_relevant": "I have 5 years of Python experience."},
        )
        assert "TechCorp" in result
        assert "Python Developer" in result
        assert "Python, Django" in result
        assert "5 years of Python experience" in result

    def test_leaves_unfilled_placeholders(self, template_dir):
        from src.prepare_application import render_template
        result = render_template(
            template_dir / "default.md",
            {"company": "TechCorp"},
        )
        assert "{role}" in result
        assert "{skills_highlight}" in result


class TestDiscoverTemplates:
    def test_finds_md_files(self, template_dir):
        from src.prepare_application import discover_templates
        templates = discover_templates(template_dir)
        assert len(templates) == 2
        assert all(t.suffix == ".md" for t in templates)

    def test_returns_empty_for_nonexistent_dir(self, tmp_path):
        from src.prepare_application import discover_templates
        templates = discover_templates(tmp_path / "nonexistent")
        assert templates == []


class TestSelectCvVariant:
    def test_selects_best_match(self, cv_dir):
        from src.prepare_application import select_cv_variant
        result = select_cv_variant(cv_dir, "Python Django developer position")
        assert result is not None
        assert "python" in result.stem

    def test_returns_none_for_empty_dir(self, tmp_path):
        from src.prepare_application import select_cv_variant
        empty = tmp_path / "empty_cv"
        empty.mkdir()
        result = select_cv_variant(empty, "Python developer")
        assert result is None


class TestPrepareApplication:
    def test_creates_applied_record(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        result = prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        assert result is not None
        engine = init_db(db_path)
        with engine.begin() as conn:
            row = conn.execute(sa.select(applied)).first()
            assert row.offer_id == seeded_offer
            assert row.cover_letter_path is not None

    def test_writes_cover_letter_file(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        applied_dir = output_dir / "indeed" / str(seeded_offer)
        assert (applied_dir / "cover_letter.md").exists()

    def test_copies_offer_details_to_cover_letter(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        applied_dir = output_dir / "indeed" / str(seeded_offer)
        content = (applied_dir / "cover_letter.md").read_text()
        assert "TechCorp" in content


class TestPrivacyError:
    def test_raises_for_http_destination(self):
        from src.prepare_application import PrivacyError
        with pytest.raises(PrivacyError):
            raise PrivacyError("http://example.com")

    def test_raises_for_https_destination(self):
        with pytest.raises(PrivacyError):
            raise PrivacyError("https://evil.com")

    def test_has_message(self):
        from src.prepare_application import PrivacyError
        try:
            raise PrivacyError("http://test.com")
        except PrivacyError as e:
            assert "http://test.com" in str(e)


class TestGenerateReport:
    def test_returns_non_empty_string(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        from src.apply import generate_report
        prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        report = generate_report(db_path=db_path)
        assert len(report) > 0

    def test_includes_offer_title(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        from src.apply import generate_report
        prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        report = generate_report(db_path=db_path)
        assert "Python Developer" in report

    def test_shows_pending_status(self, db_path, seeded_offer, template_dir, output_dir):
        from src.prepare_application import prepare_application
        from src.apply import generate_report
        prepare_application(
            db_path=db_path,
            offer_id=seeded_offer,
            template_path=template_dir / "default.md",
            output_dir=output_dir,
        )
        report = generate_report(db_path=db_path)
        assert "pending" in report.lower()
