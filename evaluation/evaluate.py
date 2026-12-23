"""Measure the detectors on labelled data, exactly as the API runs them.

    python -m evaluation.evaluate fit      # fit the image fusion on the selection half
    python -m evaluation.evaluate images   # score the held-out half (never used for fitting)
    python -m evaluation.evaluate texts    # Arabic messages + public English / Arabic sets

Images are read from `data/img` and `data/images.csv` (columns: file, set, label, gen).
Odd rows of the CSV are the selection half, even rows are the held-out half.
"""
import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FACE_SWAP_SET = "dff_insight"
BATCH = 4  # small, so it also runs on laptops with little free memory


def load_images(data: Path, held_out: bool):
    with open(data / "images.csv", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))[1 if held_out else 0::2]
    labels = np.array([row["label"] != "real" for row in rows])
    return rows, labels


def score_images(model, data: Path, rows) -> np.ndarray:
    scores = []
    for start in range(0, len(rows), BATCH):
        images = [Image.open(data / "img" / row["file"]).convert("RGB") for row in rows[start:start + BATCH]]
        scores.append(model.model_scores(images))
    return np.concatenate(scores)


def summary(name: str, truth: np.ndarray, flagged: np.ndarray) -> dict:
    caught, false_alarms = flagged[truth].mean(), flagged[~truth].mean()
    result = {
        "set": name, "positives": int(truth.sum()), "negatives": int((~truth).sum()),
        "accuracy": round(float((flagged == truth).mean()), 3),
        "balanced_accuracy": round(float((caught + 1 - false_alarms) / 2), 3),
        "caught": round(float(caught), 3), "false_alarms": round(float(false_alarms), 3),
    }
    print(result)
    return result


def fit(data: Path) -> None:
    from sklearn.linear_model import LogisticRegression

    from backend.models.deepfake_model import FUSION_FILE, DeepfakeModel

    rows, labels = load_images(data, held_out=False)
    # Face swaps are out of scope: neither model can see them, so they would only distort the fit.
    keep = np.array([row["set"] != FACE_SWAP_SET for row in rows])
    model = DeepfakeModel(fusion={"bias": 0.0, "weights": {"vit": 1.0, "swin": 1.0}})
    scores = score_images(model, data, rows)
    regression = LogisticRegression(class_weight="balanced").fit(scores[keep], labels[keep])
    vit, swin = regression.coef_[0]
    fusion = {"bias": float(regression.intercept_[0]), "weights": {"vit": float(vit), "swin": float(swin)}}
    FUSION_FILE.write_text(json.dumps(fusion, indent=2) + "\n")
    print("saved", FUSION_FILE.name, fusion)


def images(data: Path) -> dict:
    from sklearn.metrics import roc_auc_score

    from backend.models.deepfake_model import DeepfakeModel

    rows, labels = load_images(data, held_out=True)
    model = DeepfakeModel()
    probability = model.fuse(score_images(model, data, rows))
    flagged = probability >= 0.5
    sets = np.array([row["set"] for row in rows])

    swap = sets == FACE_SWAP_SET
    results = {"generated_images": summary("AI-generated vs real", labels[~swap], flagged[~swap])}
    results["generated_images"]["auc"] = round(float(roc_auc_score(labels[~swap], probability[~swap])), 3)
    for name in ("openfake_core", "openfake_reddit"):
        results[name] = summary(name, labels[sets == name], flagged[sets == name])
    results["old_stable_diffusion_faces_caught"] = round(float(flagged[sets == "dff_text2img"].mean()), 3)
    results["real_faces_false_alarms"] = round(float(flagged[sets == "dff_wiki"].mean()), 3)
    results["face_swaps_caught"] = round(float(flagged[swap].mean()), 3)
    print(json.dumps(results, indent=2))
    return results


def texts(data: Path) -> dict:
    from backend.services.phishing_service import PhishingService

    service = PhishingService()
    results = {}

    def run(name: str, items: list[tuple[str, bool]], any_unwanted: bool = False) -> None:
        predictions = [service.predict(text[:20_000]) for text, _ in items]
        # Public sets label "unwanted" mail, which covers adverts as well as phishing.
        flagged = np.array([p.is_phishing or (any_unwanted and p.result == "Spam") for p in predictions])
        results[name] = summary(name, np.array([positive for _, positive in items]), flagged)

    with open(Path(__file__).with_name("arabic_messages.csv"), encoding="utf-8") as handle:
        run("our Arabic messages", [(r["text"], r["label"] == "phishing") for r in csv.DictReader(handle)])

    for name, file, text_column, label_column, positive in (
        ("English e-mails", "phishing_email.csv", "Email Text", "Email Type", "Phishing Email"),
        ("Arabic SMS (machine-translated)", "sms_multilingual.csv", "text_ar", "labels", "spam"),
    ):
        path = data / file
        if not path.exists():
            print("skipped (file not found):", path)
            continue
        csv.field_size_limit(10**9)
        with open(path, encoding="utf-8", errors="replace") as handle:
            rows = [r for r in csv.DictReader(handle) if (r[text_column] or "").strip() not in ("", "empty")]
        chooser = random.Random(7)
        bad = chooser.sample([r for r in rows if r[label_column] == positive], 300)
        good = chooser.sample([r for r in rows if r[label_column] != positive], 300)
        run(name, [(r[text_column], r[label_column] == positive) for r in bad + good], any_unwanted=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fit", "images", "texts"))
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    arguments = parser.parse_args()
    {"fit": fit, "images": images, "texts": texts}[arguments.command](arguments.data)
