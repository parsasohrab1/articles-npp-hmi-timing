import importlib.util
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
SPEC_PATH = os.path.join(ROOT, "scripts", "run_experiment.py")


def _load_module():
    spec = importlib.util.spec_from_file_location("run_experiment", SPEC_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_provenance_has_maturity_and_public_data():
    module = _load_module()
    block = module.provenance()
    assert block["maturity_level"] == 5
    assert block["public_data"]["url"].startswith("https://")
    assert block["reproduce"] == "python scripts/run_experiment.py"


def test_results_file_keeps_provenance_and_measured_baselines():
    import json

    path = os.path.join(ROOT, "outputs", "results.json")
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    assert payload.get("maturity_level") == 5
    baselines = payload.get("baselines")
    assert baselines is not None
    if isinstance(baselines, dict):
        assert "majority_label_accuracy" in baselines
        assert "names" in baselines
    else:
        raise AssertionError("baselines must be a dict with measured majority_label_accuracy after rerun")