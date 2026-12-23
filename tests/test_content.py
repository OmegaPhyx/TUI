import re
import sys
from pathlib import Path

import pytest

from profile_app import content

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import landing  # noqa: E402


def test_both_languages_have_the_same_structure():
    english, german = content.ENGLISH, content.GERMAN
    assert english.ui.keys() == german.ui.keys()
    for field in ("bio", "facts", "jobs", "projects", "skills", "education", "certifications", "languages"):
        assert len(getattr(english, field)) == len(getattr(german, field))
    for group in ("jobs", "projects", "education"):
        for one, two in zip(getattr(english, group), getattr(german, group), strict=True):
            assert len(one.points) == len(two.points)


def test_no_phone_number_or_postcode_is_published():
    text = (ROOT / "profile_app" / "content.py").read_text(encoding="utf-8")
    assert not re.search(r"\+\d{2}[\s\d]", text)
    assert not re.search(r"(?<![\d.,])\d{5}(?!\d)", text)


@pytest.mark.parametrize("lang", ["en", "de"])
def test_landing_page_contains_the_whole_profile(lang):
    html = landing.render(lang)
    profile = content.PROFILES[lang]
    assert f'<html lang="{lang}">' in html
    for item in (*profile.jobs, *profile.education):
        assert landing.e(item.role) in html
    assert 'src="data:image/png;base64,iVBOR' in html
    for project in profile.projects:
        assert landing.e(project.name) in html
    assert f'href="{"" if lang == "en" else "../"}terminal/"' in html


@pytest.mark.parametrize("lang", ["en", "de"])
def test_a_shared_link_shows_the_card(lang):
    card = Path(landing.__file__).parent / f"card-{lang}.png"
    assert card.read_bytes()[16:24] == (1200).to_bytes(4, "big") + (630).to_bytes(4, "big")
    assert f'property="og:image" content="{content.SITE}card-{lang}.png"' in landing.render(lang)


def test_old_addresses_lead_to_the_same_page():
    assert 'url=/de/"' in landing.forward("de/")
