from datetime import datetime, timezone
import json
from pathlib import Path

DEFAULT_EXPERIMENT = {
    "experiment_id": "exp_001",
    "product": "Product X",
    "version": "1.0",
    "date": "2024-06-15",
    "number_of_users": 1000,
    "status": "completed",
    "results": (
        "Free delivery and fast loading times were the most appreciated features, "
        "with a 75% pass rate among users. Price sensitivity was a significant "
        "factor in user satisfaction, indicating that future iterations should "
        "focus on transparent pricing and value propositions."
    ),
}


def build_experiment_record(
    experiment_id,
    product,
    version,
    results,
    number_of_users=0,
    status="completed",
    date=None,
    metrics=None,
):
    """Creates a structured experiment dictionary with metadata."""
    now_iso = datetime.now(timezone.utc).isoformat()
    record = {
        "experiment_id": experiment_id,
        "product": product,
        "version": version,
        "date": date or datetime.now().strftime("%Y-%m-%d"),
        "number_of_users": number_of_users,
        "status": status,
        "results": results,
        "saved_at": now_iso,
    }
    if metrics is not None:
        record["metrics"] = metrics
    return record


def load_experiments(filepath="experiment_results.json"):
    """Loads existing experiment records as a list; returns [] if missing or empty."""
    path = Path(filepath)
    if not path.exists():
        return []
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return []
    data = json.loads(content)
    return data if isinstance(data, list) else [data]


def save_experiment_result(experiment_data, filepath="experiment_results.json", append=True):
    """Saves experiment results to JSON, optionally appending to prior runs."""
    path = Path(filepath)
    if append:
        records = load_experiments(path)
        records.append(experiment_data)
        payload = records
    else:
        payload = experiment_data

    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4)
    return path


if __name__ == "__main__":
    record = dict(DEFAULT_EXPERIMENT)
    record["saved_at"] = datetime.now(timezone.utc).isoformat()
    out_path = save_experiment_result(record, filepath="experiment_results.json", append=False)
    print(f"Experiment results saved to {out_path}")