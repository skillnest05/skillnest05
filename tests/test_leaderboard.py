import pytest
from scripts.leaderboard import apply_score_submission, validate_and_normalize_handle


def test_normalizes_at_prefix_and_rejects_invalid_handles():
    assert validate_and_normalize_handle("@Dev_Aria-1") == "Dev_Aria-1"
    with pytest.raises(ValueError):
        validate_and_normalize_handle("a")
    with pytest.raises(ValueError):
        validate_and_normalize_handle("<script>")


def test_inserts_new_leader_and_keeps_personal_best_case_insensitive():
    board = {
        "updatedAt": "2026-12-03T00:00:00Z",
        "entries": [
            {
                "handle": "skillnest05",
                "score": 1500,
                "maxCombo": 3,
                "achievedAt": "2026-12-03T00:00:00Z",
                "isCreatorBenchmark": True,
            }
        ],
    }
    updated = apply_score_submission(board, "dev_aria", 2400, 4, "2026-12-03T01:00:00Z")
    assert [e["handle"] for e in updated["entries"]] == ["dev_aria", "skillnest05"]
    lower = apply_score_submission(updated, "DEV_ARIA", 1200, 2, "2026-12-03T02:00:00Z")
    assert lower["entries"][0]["score"] == 2400


def test_rejects_out_of_range_values_and_truncates_top_10():
    board = {"updatedAt": "2026-12-03T00:00:00Z", "entries": []}
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 0, 1, "2026-12-03T00:00:00Z")
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 500001, 1, "2026-12-03T00:00:00Z")
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 100, 51, "2026-12-03T00:00:00Z")
    for i in range(12):
        board = apply_score_submission(board, f"player_{i}", 100 + i * 50, 2, "2026-12-03T00:00:00Z")
    assert len(board["entries"]) == 10
    assert board["entries"][0]["score"] == 650
