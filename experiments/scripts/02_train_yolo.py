"""Fine-tune YOLOv8n and YOLOv8s (COCO-pretrained) on the strawberry
disease dataset, three seeds each, then evaluate every run on the held-out
official test split. All outputs go to experiments/runs/ and a summary
CSV to experiments/results/yolo_runs.csv.

Usage: python 02_train_yolo.py <dataset.yaml> <exp_root> [--epochs 100]
"""
import argparse
import csv
import json
import time
from pathlib import Path

from ultralytics import YOLO


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data")
    p.add_argument("root")
    p.add_argument("--epochs", type=int, default=100)
    p.add_argument("--models", default="yolov8n,yolov8s")
    p.add_argument("--seeds", default="0,1,2")
    a = p.parse_args()

    root = Path(a.root)
    runs = root / "runs"
    res_dir = root / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    out_csv = res_dir / "yolo_runs.csv"
    done = set()
    if out_csv.exists():
        with out_csv.open() as f:
            done = {(r["model"], r["seed"]) for r in csv.DictReader(f)}

    for m in a.models.split(","):
        for s in a.seeds.split(","):
            if (m, s) in done:
                print("skip", m, s)
                continue
            name = f"{m}_seed{s}"
            t0 = time.time()
            model = YOLO(f"{m}.pt")
            model.train(
                data=a.data, epochs=a.epochs, imgsz=640, batch=16, device=0,
                seed=int(s), deterministic=True, patience=20, workers=4,
                optimizer="SGD", lr0=0.01, lrf=0.01, momentum=0.937,
                weight_decay=0.0005, warmup_epochs=3, cos_lr=True,
                project=str(runs), name=name, exist_ok=True, plots=True,
                verbose=False,
            )
            train_min = (time.time() - t0) / 60
            best = runs / name / "weights" / "best.pt"
            ev = YOLO(str(best)).val(
                data=a.data, split="test", imgsz=640, batch=16, device=0,
                conf=0.001, iou=0.7, project=str(runs), name=f"{name}_test",
                exist_ok=True, plots=True, verbose=True,
            )
            names = ev.names
            per_class = {}
            for i, c in enumerate(ev.box.ap_class_index):
                pc = ev.box.class_result(i)  # p, r, ap50, ap50-95
                per_class[names[int(c)]] = [round(float(x), 4) for x in pc]
            p_, r_ = float(ev.box.mp), float(ev.box.mr)
            f1 = 2 * p_ * r_ / (p_ + r_) if p_ + r_ else 0.0
            row = {
                "model": m, "seed": s, "epochs_run": a.epochs,
                "precision": round(p_, 4), "recall": round(r_, 4),
                "f1": round(f1, 4), "map50": round(float(ev.box.map50), 4),
                "map50_95": round(float(ev.box.map), 4),
                "infer_ms": round(float(ev.speed["inference"]), 2),
                "train_min": round(train_min, 1),
                "per_class": json.dumps(per_class),
            }
            new = not out_csv.exists()
            with out_csv.open("a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(row))
                if new:
                    w.writeheader()
                w.writerow(row)
            print("DONE", row)


if __name__ == "__main__":
    main()
