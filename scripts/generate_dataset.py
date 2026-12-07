import argparse
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter

IMAGE_SIZE = 64
BASE_COLOR = np.array([236, 196, 214])
STAGE_PROBABILITIES = [0.30, 0.30, 0.25, 0.15]

SCENARIOS = {
    "base": dict(hard_fraction=0.15, malignant_prior=0.50, color_shift=0, noise_sd=7, radius_scale=1.0, extra_blur=0.0),
    "mild": dict(hard_fraction=0.20, malignant_prior=0.50, color_shift=10, noise_sd=10, radius_scale=1.0, extra_blur=0.0),
    "moderate": dict(hard_fraction=0.30, malignant_prior=0.40, color_shift=20, noise_sd=14, radius_scale=0.9, extra_blur=0.0),
    "severe": dict(hard_fraction=0.40, malignant_prior=0.30, color_shift=30, noise_sd=18, radius_scale=0.8, extra_blur=1.5),
}

COLUMNS = [
    "image_id", "filename", "diagnosis", "label", "tumor_stage", "nucleus_count",
    "mean_nucleus_radius_px", "nucleus_radius_std", "irregularity_score", "nuclear_darkness",
    "mean_pixel_intensity", "patient_age", "sex", "smoker", "family_history", "borderline_case",
]


def make_canvas(rng, settings):
    background = BASE_COLOR + rng.normal(0, 6, 3)
    if settings["color_shift"] > 0:
        background = background + rng.uniform(-settings["color_shift"], settings["color_shift"], 3)
    pixels = np.ones((IMAGE_SIZE, IMAGE_SIZE, 3)) * background
    pixels = pixels + rng.normal(0, settings["noise_sd"], (IMAGE_SIZE, IMAGE_SIZE, 3))
    canvas = Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    if settings["extra_blur"] > 0:
        canvas = canvas.filter(ImageFilter.GaussianBlur(settings["extra_blur"]))
    return canvas


def draw_morphology(rng, malignant_like, stage):
    if malignant_like:
        count = int(rng.integers(10, 22) + stage * 2)
        base_radius = rng.uniform(4, 5.5) + stage * 0.3
        spread = rng.uniform(0.9, 1.8)
        darkness = rng.uniform(0.5, 0.85)
        irregularity = rng.uniform(0.2, 0.5)
    else:
        count = int(rng.integers(4, 10))
        base_radius = rng.uniform(2.8, 4)
        spread = rng.uniform(0.2, 0.6)
        darkness = rng.uniform(0.25, 0.5)
        irregularity = rng.uniform(0, 0.15)
    return count, base_radius, spread, darkness, irregularity


def draw_nuclei(rng, canvas, count, base_radius, spread, darkness, irregularity):
    painter = ImageDraw.Draw(canvas, "RGBA")
    radii = []
    for _ in range(count):
        radius = max(2, rng.normal(base_radius, spread))
        radii.append(radius)
        cx, cy = rng.uniform(radius, IMAGE_SIZE - radius, 2)
        halo = radius * 1.6
        painter.ellipse([cx - halo, cy - halo, cx + halo, cy + halo], fill=(245, 215, 228, 120))
        angles = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        vertex_radius = np.clip(radius * (1 + rng.normal(0, irregularity, 12)), 1.2, None)
        outline = [(cx + vertex_radius[j] * np.cos(angles[j]), cy + vertex_radius[j] * np.sin(angles[j])) for j in range(12)]
        color = (int(90 - darkness * 70), int(50 - darkness * 40), int(140 - darkness * 80), 230)
        painter.polygon(outline, fill=color)
    return radii


def generate_sample(job):
    index, scenario, seed, out_dir = job
    settings = SCENARIOS[scenario]
    rng = np.random.default_rng(seed + index)
    malignant = rng.random() < settings["malignant_prior"]
    borderline = rng.random() < settings["hard_fraction"]
    stage = int(rng.choice([1, 2, 3, 4], p=STAGE_PROBABILITIES)) if malignant else 0

    canvas = make_canvas(rng, settings)
    count, base_radius, spread, darkness, irregularity = draw_morphology(rng, malignant ^ borderline, stage)
    if borderline:
        count = int((count + 8) / 1.5)
    radii = draw_nuclei(rng, canvas, count, base_radius * settings["radius_scale"], spread, darkness, irregularity)

    filename = f"img_{index:05d}.png"
    canvas.save(Path(out_dir) / "images" / filename, optimize=True)
    intensity = float(np.asarray(canvas.convert("L"), dtype=float).mean())
    age = int(np.clip(rng.normal(62 if malignant else 48, 12), 20, 92))

    return {
        "image_id": index,
        "filename": filename,
        "diagnosis": "malignant" if malignant else "benign",
        "label": int(malignant),
        "tumor_stage": stage,
        "nucleus_count": count,
        "mean_nucleus_radius_px": round(float(np.mean(radii)), 2),
        "nucleus_radius_std": round(float(np.std(radii)), 2),
        "irregularity_score": round(float(irregularity), 3),
        "nuclear_darkness": round(float(darkness), 3),
        "mean_pixel_intensity": round(intensity, 2),
        "patient_age": age,
        "sex": str(rng.choice(["F", "M"])),
        "smoker": int(rng.random() < (0.45 if malignant else 0.20)),
        "family_history": int(rng.random() < (0.35 if malignant else 0.12)),
        "borderline_case": int(borderline),
    }


def generate(n_samples, out_dir, scenario="base", seed=1000, workers=None):
    if scenario not in SCENARIOS:
        raise ValueError(f"scenario must be one of {sorted(SCENARIOS)}")
    out_dir = Path(out_dir)
    (out_dir / "images").mkdir(parents=True, exist_ok=True)
    jobs = [(i, scenario, seed, str(out_dir)) for i in range(n_samples)]
    with Pool(workers) as pool:
        records = pool.map(generate_sample, jobs, chunksize=200)
    table = pd.DataFrame(records, columns=COLUMNS)
    table.to_csv(out_dir / "labels.csv", index=False)
    return table


def parse_arguments():
    parser = argparse.ArgumentParser(description="Generate the synthetic Oncotriage histopathology dataset.")
    parser.add_argument("--scenario", default="base", choices=[*SCENARIOS, "all"])
    parser.add_argument("--n", type=int, default=50000, dest="n_samples")
    parser.add_argument("--out", default="data/oncotriage_50k")
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=None)
    return parser.parse_args()


def main():
    args = parse_arguments()
    if args.scenario == "all":
        for offset, name in enumerate(SCENARIOS):
            table = generate(args.n_samples, Path(args.out) / name, name, args.seed + offset * 1_000_000, args.workers)
            print(f"{name}: {len(table)} samples, malignant share {table['label'].mean():.3f}")
    else:
        table = generate(args.n_samples, args.out, args.scenario, args.seed, args.workers)
        print(f"{args.scenario}: {len(table)} samples, malignant share {table['label'].mean():.3f}")


if __name__ == "__main__":
    main()
