from flowcurriculum_r0.common.run_metadata import attach_run_metadata


def test_attach_run_metadata_adds_config_and_git_fields(tmp_path) -> None:
    root = tmp_path
    config = {"run_name": "unit"}
    payload = attach_run_metadata({"value": 1}, root, "configs/unit.json", config)

    assert payload["value"] == 1
    assert payload["metadata"]["config"] == config
    assert payload["metadata"]["config_path"] == "configs/unit.json"
    assert "timestamp_utc" in payload["metadata"]
    assert "command" in payload["metadata"]
    assert set(payload["metadata"]["git"]) == {"commit", "branch", "dirty"}
