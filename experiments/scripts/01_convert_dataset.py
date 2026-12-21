"""Convert the Afzaal et al. (2021) strawberry disease dataset (Supervisely
polygon JSON, DatasetNinja mirror, CC BY 4.0) into YOLO detection format.

The official train/val/test split of the release is kept unchanged.
Each polygon becomes one axis-aligned box (min/max of its vertices).
Usage: python 01_convert_dataset.py <raw_dir> <out_dir>
"""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

CLASSES = [
    "angular_leafspot",
    "anthracnose_fruit_rot",
    "blossom_blight",
    "gray_mold",
    "leaf_spot",
    "powdery_mildew_fruit",
    "powdery_mildew_leaf",
]


def convert(raw: Path, out: Path) -> None:
    stats = {}
    for split in ("train", "val", "test"):
        (out / split / "images").mkdir(parents=True, exist_ok=True)
        (out / split / "labels").mkdir(parents=True, exist_ok=True)
        n_img, inst, skipped = 0, Counter(), 0
        for ann_path in sorted((raw / split / "ann").glob("*.json")):
            img_name = ann_path.name[: -len(".json")]
            img_path = raw / split / "img" / img_name
            if not img_path.exists():
                skipped += 1
                continue
            ann = json.loads(ann_path.read_text(encoding="utf-8"))
            w, h = ann["size"]["width"], ann["size"]["height"]
            lines = []
            for obj in ann["objects"]:
                if obj["classTitle"] not in CLASSES:
                    continue
                pts = obj["points"]["exterior"]
                xs = [min(max(p[0], 0), w) for p in pts]
                ys = [min(max(p[1], 0), h) for p in pts]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                if x1 - x0 < 2 or y1 - y0 < 2:
                    continue
                c = CLASSES.index(obj["classTitle"])
                lines.append(
                    f"{c} {(x0 + x1) / 2 / w:.6f} {(y0 + y1) / 2 / h:.6f} "
                    f"{(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}"
                )
                inst[obj["classTitle"]] += 1
            shutil.copy2(img_path, out / split / "images" / img_name)
            stem = Path(img_name).stem
            (out / split / "labels" / f"{stem}.txt").write_text("\n".join(lines))
            n_img += 1
        stats[split] = {"images": n_img, "instances": dict(inst), "skipped": skipped}

    yaml = [f"path: {out.resolve().as_posix()}", "train: train/images",
            "val: val/images", "test: test/images", "names:"]
    yaml += [f"  {i}: {c}" for i, c in enumerate(CLASSES)]
    (out / "dataset.yaml").write_text("\n".join(yaml) + "\n")
    (out / "split_stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
