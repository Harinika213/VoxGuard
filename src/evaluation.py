import json
from pathlib import Path

from src.analyzer.rules import analyze_transcript


DATASET_PATH = Path("sample_data/evaluation_dataset.json")


POLICY_IDS = ["VG001", "VG002"]


def calculate_metrics(tp, fp, tn, fn):

    total = tp + fp + tn + fn

    accuracy = (tp + tn) / total if total else 0

    precision = tp / (tp + fp) if (tp + fp) else 0

    recall = tp / (tp + fn) if (tp + fn) else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) else 0
    )

    return {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4)
    }


def evaluate_dataset():

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = {
        policy: {"TP": 0, "FP": 0, "TN": 0, "FN": 0}
        for policy in POLICY_IDS
    }

    wrong_policy_predictions = 0

    for sample in dataset:

        findings = analyze_transcript(sample["transcript"])

        predicted_policies = {
            finding["policy_id"]
            for finding in findings
        }

        expected_policy = sample["expected_policy"]

        for policy in POLICY_IDS:

            actual = expected_policy == policy
            predicted = policy in predicted_policies

            if actual and predicted:
                results[policy]["TP"] += 1

            elif not actual and predicted:
                results[policy]["FP"] += 1

            elif not actual and not predicted:
                results[policy]["TN"] += 1

            else:
                results[policy]["FN"] += 1

        if expected_policy and predicted_policies:
            if expected_policy not in predicted_policies:
                wrong_policy_predictions += 1

    policy_metrics = {}

    for policy, counts in results.items():

        policy_metrics[policy] = calculate_metrics(
            counts["TP"],
            counts["FP"],
            counts["TN"],
            counts["FN"]
        )

    return {
        "total_samples": len(dataset),
        "policy_counts": results,
        "policy_metrics": policy_metrics,
        "wrong_policy_predictions": wrong_policy_predictions
    }


if __name__ == "__main__":

    report = evaluate_dataset()

    print("\n========== VOXGUARD POLICY EVALUATION ==========")

    print("Total samples:", report["total_samples"])

    for policy, counts in report["policy_counts"].items():

        print(f"\nPolicy: {policy}")
        print("TP:", counts["TP"])
        print("FP:", counts["FP"])
        print("TN:", counts["TN"])
        print("FN:", counts["FN"])

        print("Metrics:")

        for metric, value in report["policy_metrics"][policy].items():
            print(f"{metric}: {value * 100:.2f}%")

    print(
        "\nWrong policy predictions:",
        report["wrong_policy_predictions"]
    )

    print("\n================================================")