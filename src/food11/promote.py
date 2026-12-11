"""Apply the lecture's two-standard-error model promotion gate."""
import argparse
import math
import os


def gate(candidate: float, champion: float, n: int):
    if not 0 <= candidate <= 1 or not 0 <= champion <= 1 or n <= 0:
        raise ValueError("Invalid accuracy or test size")
    se = math.sqrt(champion * (1 - champion) / n)
    return candidate >= champion + 2 * se, se


def promote(client, version, n=None):
    candidate = client.get_model_version("food11", str(version))
    champion = client.get_model_version_by_alias("food11", "champion")
    a = client.get_run(candidate.run_id).data
    b = client.get_run(champion.run_id).data
    if a.params.get("dataset") != b.params.get("dataset"):
        raise ValueError("Compare models on the same dataset")
    sizes = [int(run.params["test_size"]) for run in (a, b)]
    if sizes[0] != sizes[1] or (n is not None and n != sizes[0]):
        raise ValueError("Test sizes must match")
    candidate_acc, champion_acc = a.metrics["test_accuracy"], b.metrics["test_accuracy"]
    accepted, se = gate(candidate_acc, champion_acc, sizes[0])
    alias = "champion" if accepted else "challenger"
    for key, value in {"decision": alias, "candidate_accuracy": candidate_acc,
                       "champion_accuracy": champion_acc, "two_se": 2 * se,
                       "test_size": sizes[0]}.items():
        client.set_model_version_tag("food11", str(version), key, str(value))
    client.set_registered_model_alias("food11", alias, str(version))
    print(f"candidate={candidate_acc:.6f} champion={champion_acc:.6f} "
          f"n={sizes[0]} 2se={2 * se:.6f} decision={alias}")
    return alias


if __name__ == "__main__":
    import mlflow
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", type=int, required=True)
    parser.add_argument("--test-size", type=int)
    args = parser.parse_args()
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
    promote(mlflow.MlflowClient(), args.version, args.test_size)
