"""Evaluate a consented/licensed face dataset and recommend a match threshold.

Expected layout: dataset/<identity_name>/*.jpg. The first valid image becomes
the enrollment reference; remaining images become genuine queries. Every query
is also compared with other identities to produce impostor scores.
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from backend.face_engine import create_embedding, validate_enrollment_face


def calculate_metrics(genuine, impostor, threshold: float) -> dict:
    genuine = np.asarray(genuine, dtype=float)
    impostor = np.asarray(impostor, dtype=float)
    false_rejections = int(np.sum(genuine < threshold))
    false_acceptances = int(np.sum(impostor >= threshold))
    frr = false_rejections / len(genuine) if len(genuine) else 0.0
    far = false_acceptances / len(impostor) if len(impostor) else 0.0
    correct = (len(genuine) - false_rejections) + (len(impostor) - false_acceptances)
    total = len(genuine) + len(impostor)
    return {
        "threshold": round(float(threshold), 4),
        "far": round(float(far), 6),
        "frr": round(float(frr), 6),
        "accuracy": round(float(correct / total if total else 0.0), 6),
        "genuine_comparisons": int(len(genuine)),
        "impostor_comparisons": int(len(impostor)),
    }


def recommend_threshold(genuine, impostor) -> dict:
    candidates = [round(value, 2) for value in np.arange(0.40, 0.951, 0.01)]
    reports = [calculate_metrics(genuine, impostor, threshold) for threshold in candidates]
    return min(reports, key=lambda report: (abs(report["far"] - report["frr"]), report["far"] + report["frr"]))


def _embedding(path: Path):
    frame = cv2.imread(str(path))
    if frame is None:
        return None
    try:
        face, _quality = validate_enrollment_face(frame)
        return create_embedding(face)
    except Exception as exc:
        print(f"Skipped {path}: {exc}")
        return None


def evaluate_dataset(dataset_dir: Path) -> dict:
    identities = {}
    for identity_dir in sorted(path for path in dataset_dir.iterdir() if path.is_dir()):
        embeddings = []
        for image_path in sorted(identity_dir.glob("*")):
            if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            embedding = _embedding(image_path)
            if embedding is not None:
                embeddings.append(embedding)
        if len(embeddings) >= 2:
            identities[identity_dir.name] = embeddings
    if len(identities) < 2:
        raise ValueError("Evaluation requires at least two identities with two valid images each.")

    references = {name: vectors[0] for name, vectors in identities.items()}
    genuine, impostor = [], []
    for name, vectors in identities.items():
        for query in vectors[1:]:
            genuine.append(float(np.dot(query, references[name])))
            impostor.extend(
                float(np.dot(query, reference))
                for other_name, reference in references.items()
                if other_name != name
            )
    recommendation = recommend_threshold(genuine, impostor)
    return {
        "identities": len(identities),
        "recommended": recommendation,
        "configured_threshold": calculate_metrics(genuine, impostor, threshold=0.70),
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate FaceNet verification performance")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output", type=Path, default=Path("evaluation-results.json"))
    args = parser.parse_args()
    report = evaluate_dataset(args.dataset.resolve())
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
