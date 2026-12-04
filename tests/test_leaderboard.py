import pytest
from scripts.leaderboard import (
    apply_score_submission,
    load_leaderboard,
    main,
    save_leaderboard,
    validate_and_normalize_handle,
)


def test_normalizes_at_prefix_and_rejects_invalid_handles():
    assert validate_and_normalize_handle("@Dev_Aria-1") == "Dev_Aria-1"
    assert validate_and_normalize_handle("_under") == "_under"
    assert validate_and_normalize_handle("@-dash") == "-dash"
    assert validate_and_normalize_handle("a" * 20) == "a" * 20
    with pytest.raises(ValueError):
        validate_and_normalize_handle("a")
    with pytest.raises(ValueError):
        validate_and_normalize_handle("a" * 21)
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
        apply_score_submission(board, "valid_user", 100, 0, "2026-12-03T00:00:00Z")
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 100, 51, "2026-12-03T00:00:00Z")
    for i in range(12):
        board = apply_score_submission(board, f"player_{i}", 100 + i * 50, 2, "2026-12-03T00:00:00Z")
    assert len(board["entries"]) == 10
    assert board["entries"][0]["score"] == 650


def test_load_save_and_cli_main_roundtrip(tmp_path):
    board_path = tmp_path / "nested" / "leaderboard.json"
    initial = {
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
    save_leaderboard(board_path, initial)
    loaded = load_leaderboard(board_path)
    assert loaded == initial

    exit_code = main(
        [
            "--handle",
            "@_new_player",
            "--score",
            "2100",
            "--max-combo",
            "1",
            "--submitted-at",
            "2026-12-03T04:00:00Z",
            "--file",
            str(board_path),
        ]
    )
    assert exit_code == 0
    after_other = load_leaderboard(board_path)
    assert [e["handle"] for e in after_other["entries"]] == ["_new_player", "skillnest05"]
    assert after_other["entries"][1]["isCreatorBenchmark"] is True

    assert (
        main(
            [
                "--handle",
                "skillnest05",
                "--score",
                "3000",
                "--max-combo",
                "6",
                "--submitted-at",
                "2026-12-03T05:00:00Z",
                "--file",
                str(board_path),
            ]
        )
        == 0
    )
    after_creator = load_leaderboard(board_path)
    assert [e["handle"] for e in after_creator["entries"]] == ["skillnest05", "_new_player"]
    assert after_creator["entries"][0]["score"] == 3000
    assert "isCreatorBenchmark" not in after_creator["entries"][0]


def test_cli_main_accepts_dash_prefixed_handles_via_equals_syntax(tmp_path):
    board_path = tmp_path / "leaderboard.json"
    initial = {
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
    save_leaderboard(board_path, initial)

    assert (
        main(
            [
                "--handle=-dash",
                "--score=1800",
                "--max-combo=4",
                "--submitted-at=2026-12-03T06:00:00Z",
                f"--file={board_path}",
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "--handle=--help",
                "--score=2200",
                "--max-combo=5",
                "--submitted-at=2026-12-03T07:00:00Z",
                f"--file={board_path}",
            ]
        )
        == 0
    )

    updated = load_leaderboard(board_path)
    assert [e["handle"] for e in updated["entries"]] == ["--help", "-dash", "skillnest05"]


def test_rejects_invalid_and_out_of_range_timestamps():
    board = {"updatedAt": "2026-12-03T00:00:00Z", "entries": []}
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 500, 2, "not-a-date")
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 500, 2, "1999-01-01T00:00:00Z")
    with pytest.raises(ValueError):
        apply_score_submission(board, "valid_user", 500, 2, "2026-12-03T00:00:00Z" + " " * 60)

