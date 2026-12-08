"""Second-pass fact check of the analysis draft (2026-12-08 summary audit)."""

import pytest

from src.config import settings
from src.llm import service as llm_service

DRAFT = {
    "language": "tr",
    "summary": {"short": "Kaldırılması enflasyonu rahatlatır.", "detailed": "Uzun taslak."},
    "key_points": ["Eşel mobil enflasyonu rahatlatır."],
    "topic_segments": [
        {
            "subtopic": "enflasyon",
            "summary": "Enflasyonu rahatlatabilir.",
            "key_levels": ["%30", "%55 indirim"],
            "start_time": "12:00",
            "stance": "positive",
        },
        {"subtopic": "altin", "summary": "Altın yorumu.", "key_levels": ["4.800 dolar"]},
    ],
}

VERIFIED = {
    "summary": {"short": "Kaldırılmasının enflasyon etkisi olacağını söylüyor.", "detailed": ""},
    "key_points": ["Eşel mobilin kaldırılması enflasyonu artırır."],
    "segments": [{"index": 0, "summary": "Enflasyon etkisi olacak.", "key_levels": ["%30"]}],
    "changes": ["rahatlatır → enflasyon etkisi olacaktır (12:29)"],
}


def _fake_calls(responses):
    calls = []

    def fake(prompt, *, purpose="default"):
        calls.append((purpose, prompt))
        item = responses[purpose]
        if isinstance(item, Exception):
            raise item
        return item

    return fake, calls


def _run(monkeypatch, responses, enabled=True):
    fake, calls = _fake_calls(responses)
    monkeypatch.setattr(llm_service, "_call_llm_json", fake)
    monkeypatch.setattr(settings, "ANALYSIS_VERIFY_ENABLED", enabled)
    payload = llm_service.generate_analysis_json(
        source_platform="youtube",
        channel_name="Kanal",
        speaker_name="Kişi",
        video_title="Video",
        published_at="2026-12-08",
        source_url="https://youtu.be/x",
        transcript="[12:29] bir enflasyon etkisi olacaktır",
        output_language="tr",
    )
    return payload, calls


def test_verify_pass_overwrites_checked_fields_and_keeps_the_rest(monkeypatch):
    payload, calls = _run(monkeypatch, {"analysis": DRAFT, "analysis_verify": VERIFIED})

    assert [purpose for purpose, _ in calls] == ["analysis", "analysis_verify"]
    verify_prompt = calls[1][1]
    assert "[12:29] bir enflasyon etkisi olacaktır" in verify_prompt
    assert "Enflasyonu rahatlatabilir." in verify_prompt

    assert payload["summary"]["short"] == "Kaldırılmasının enflasyon etkisi olacağını söylüyor."
    assert payload["summary"]["detailed"] == "Uzun taslak."  # empty answer keeps the draft
    assert payload["key_points"] == ["Eşel mobilin kaldırılması enflasyonu artırır."]
    first, second = payload["topic_segments"]
    assert first["summary"] == "Enflasyon etkisi olacak."
    assert first["key_levels"] == ["%30"]
    assert first["start_time"] == "12:00" and first["stance"] == "positive"
    assert second == DRAFT["topic_segments"][1]  # not returned → unchanged
    assert DRAFT["topic_segments"][0]["summary"] == "Enflasyonu rahatlatabilir."  # no mutation


def test_verify_failure_keeps_the_draft(monkeypatch):
    payload, _ = _run(
        monkeypatch,
        {"analysis": DRAFT, "analysis_verify": llm_service.LLMGenerationError("down")},
    )
    assert payload == DRAFT


@pytest.mark.parametrize(
    "bad",
    [
        {},
        {"summary": "x", "key_points": "y", "segments": "z"},
        {"segments": [{"index": 9, "summary": "out of range"}, {"index": "0", "summary": "str"}]},
    ],
)
def test_malformed_verify_output_keeps_the_draft(monkeypatch, bad):
    payload, _ = _run(monkeypatch, {"analysis": DRAFT, "analysis_verify": bad})
    assert payload == DRAFT


def test_verify_can_be_switched_off(monkeypatch):
    payload, calls = _run(monkeypatch, {"analysis": DRAFT}, enabled=False)
    assert [purpose for purpose, _ in calls] == ["analysis"]
    assert payload == DRAFT


def test_verify_effort_setting_is_used(monkeypatch):
    monkeypatch.setattr(settings, "MINIMAX_EFFORT_ANALYSIS_VERIFY", "high")
    assert llm_service.reasoning_effort_for("analysis_verify") == "high"
