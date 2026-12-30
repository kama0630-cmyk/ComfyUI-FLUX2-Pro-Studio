#!/usr/bin/env python3
"""Optional & shared encoder/utility model downloader for ComfyUI-FLUX2-Pro-Studio.

Downloads:
  - encoders  : Shared FLUX.2 Klein 9B Qwen3-8B FP8 text encoder and FLUX.2 VAE
  - detailers : Optional Zone 4-1..4-4 detailer models (SAM ViT-B, face_yolov8m, Eyeful_v2-Paired, hand_yolov8s, foot-yolov8x-v20)
  - seedvr2   : Optional Zone 5-1/5-2 1-step restoration & 2K upscaler (seedvr2_3b_int8_convrot + seedvr2_ema_vae_fp16)
  - intimate  : Opt-in Zone 4-5 adult anatomy YOLO detector (vagina-v4.2.pt; NOT included in --group all)

Zero third-party checkpoints or LoRAs are bundled or promoted. Select any FLUX.2 Klein 9B
diffusion model (.safetensors or .gguf) you prefer in Zone 1.
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    key: str
    group: str
    rel_path: str
    url: str
    description: str


MODELS: list[ModelSpec] = [
    # Group: encoders (Shared FLUX.2 Klein 9B Qwen3-8B Text Encoder & VAE)
    ModelSpec(
        key="qwen_3_8b_fp8mixed",
        group="encoders",
        rel_path="text_encoders/qwen_3_8b_fp8mixed.safetensors",
        url="https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/resolve/main/split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors",
        description="FLUX.2 Klein 9B Qwen3-8B FP8 text encoder (Zone 1 CLIPLoader, type: flux2)",
    ),
    ModelSpec(
        key="flux2_vae",
        group="encoders",
        rel_path="vae/flux2-vae.safetensors",
        url="https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/vae/flux2-vae.safetensors",
        description="FLUX.2 AutoEncoder VAE (Zone 1 VAELoader, Apache-2.0)",
    ),
    # Group: encoders_4b (Optional FLUX.2 Klein 4B Qwen3-4B Text Encoder, Apache-2.0)
    ModelSpec(
        key="qwen_3_4b",
        group="encoders_4b",
        rel_path="text_encoders/qwen_3_4b.safetensors",
        url="https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors",
        description="FLUX.2 Klein 4B Qwen3-4B text encoder (Zone 1-4b CLIPLoader, type: flux2, Apache-2.0)",
    ),
    # Group: detailers (Zone 4 Optional Selective Detailers)
    ModelSpec(
        key="sam_vit_b",
        group="detailers",
        rel_path="sams/sam_vit_b_01ec64.pth",
        url="https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth",
        description="Meta SAM ViT-B segmenter (seamless contour masking in Zone 1-6)",
    ),
    ModelSpec(
        key="face_yolov8m",
        group="detailers",
        rel_path="ultralytics/bbox/face_yolov8m.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt",
        description="YOLOv8m face detector (Zone 4-1 Face Detailer)",
    ),
    ModelSpec(
        key="eyeful_v2",
        group="detailers",
        rel_path="ultralytics/bbox/Eyeful_v2-Paired.pt",
        url="https://huggingface.co/ashllay/YOLO_Models/resolve/main/bbox/Eyeful_v2-Paired.pt",
        description="Eyeful v2 paired iris/lashes detector (Zone 4-2 Eyes Detailer)",
    ),
    ModelSpec(
        key="hand_yolov8s",
        group="detailers",
        rel_path="ultralytics/bbox/hand_yolov8s.pt",
        url="https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt",
        description="YOLOv8s hand detector (Zone 4-3 Hands Detailer)",
    ),
    ModelSpec(
        key="foot_yolov8x",
        group="detailers",
        rel_path="ultralytics/bbox/foot-yolov8x-v20.pt",
        url="https://huggingface.co/vladmandic/yolo-detailers/resolve/main/foot-yolov8x-v20.pt",
        description="YOLOv8x feet/lower-body detector (Zone 4-4 Feet Detailer)",
    ),
    # Group: seedvr2 (Zone 5-1/5-2 1-Step AI Restoration & 2K Upscaler)
    ModelSpec(
        key="seedvr2_3b_int8",
        group="seedvr2",
        rel_path="diffusion_models/seedvr2_3b_int8_convrot.safetensors",
        url="https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors",
        description="SeedVR2 3B INT8 1-step restoration & 2K upscaler (Zone 5-1/5-2)",
    ),
    ModelSpec(
        key="seedvr2_vae",
        group="seedvr2",
        rel_path="vae/seedvr2_ema_vae_fp16.safetensors",
        url="https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors",
        description="SeedVR2 dedicated EMA FP16 VAE (Zone 5-1/5-2)",
    ),
    # Group: intimate (Opt-in Zone 4-5 NSFW Anatomy & Body Detailer)
    ModelSpec(
        key="intimate_yolo",
        group="intimate",
        rel_path="ultralytics/bbox/vagina-v4.2.pt",
        url="https://huggingface.co/kuuroo/U_ltralytics/resolve/main/bbox/vagina-v4.2.pt",
        description="Optional adult anatomy YOLO detector for Zone 4-5 (swappable with any chest/body/intimate .pt)",
    ),
]

SPECIALIZED_DETECTOR_NOTE = (
    "Note on Zone 4-5 (Optional Intimate & Body Detailer - NSFW):\n"
    "  Zone 4-5 ships bypassed by default so SFW users never experience errors or extra\n"
    "  downloads unless enabled. It is pre-wired with vagina-v4.2.pt (available via\n"
    "  1-click Missing Models or `--group intimate`), and you can swap [4-5a] freely\n"
    "  with any female/male chest, body, or intimate YOLO .pt inside models/ultralytics/bbox/."
)


def detect_models_dir() -> pathlib.Path:
    """Resolve ComfyUI/models relative to ComfyUI/custom_nodes/ComfyUI-FLUX2-Pro-Studio."""
    here = pathlib.Path(__file__).resolve()
    candidates = [
        here.parents[2] / "models",
        here.parent / "models",
        pathlib.Path.cwd() / "models",
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    return here.parents[2] / "models"


def format_bytes(num_bytes: int) -> str:
    units = ("B", "KB", "MB", "GB")
    size = float(num_bytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"


def download_file(spec: ModelSpec, models_dir: pathlib.Path, force: bool = False) -> None:
    dest = models_dir / spec.rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        print(f"[SKIP] {spec.key}: already exists at {dest}")
        return

    tmp_path = dest.with_name(dest.name + ".part")
    print(f"[DOWN] {spec.key} -> {dest}")
    print(f"       URL: {spec.url}")

    req = urllib.request.Request(spec.url, headers={"User-Agent": "ComfyUI-FLUX2-Pro-Studio/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp, tmp_path.open("wb") as out_f:
            total = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            chunk_size = 1024 * 256
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out_f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = (downloaded / total) * 100.0
                    print(
                        f"\r       {pct:5.1f}% ({format_bytes(downloaded)} / {format_bytes(total)})",
                        end="",
                        flush=True,
                    )
                else:
                    print(f"\r       {format_bytes(downloaded)}", end="", flush=True)
        print()
        tmp_path.replace(dest)
        print(f"[DONE] Saved {dest}")
    except Exception as exc:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        print(f"\n[FAIL] {spec.key}: {exc}", file=sys.stderr)
        raise


def print_catalog(models_dir: pathlib.Path) -> None:
    print(f"Target models directory: {models_dir}\n")
    current_group = None
    for m in MODELS:
        if m.group != current_group:
            current_group = m.group
            print(f"[{current_group.upper()}]")
        exists = (models_dir / m.rel_path).exists()
        status = "INSTALLED" if exists else "missing"
        print(f"  - {m.key:18s} [{status:9s}] -> {m.rel_path}")
        print(f"    {m.description}")
        print(f"    {m.url}")
    print("\n" + SPECIALIZED_DETECTOR_NOTE)


def interactive_select(models_dir: pathlib.Path, force: bool) -> int:
    print("=== FLUX.2 Klein Pro Studio - Optional & Shared Model Downloader ===")
    print(f"Models directory: {models_dir}\n")
    print("Choose a group to download:")
    print("  1. encoders     - Shared FLUX.2 Klein Qwen3-8B FP8 text encoder and flux2-vae")
    print("  2. encoders_4b  - Optional FLUX.2 Klein 4B Qwen3-4B text encoder (Apache-2.0)")
    print("  3. detailers    - Zone 4-1..4-4 Detailers (SAM ViT-B, Face, Eyeful Eyes, Hands, Feet)")
    print("  4. seedvr2      - Zone 5-1/5-2 SeedVR2 3B INT8 + EMA VAE")
    print("  5. all          - Download all core/SFW models above (excludes opt-in intimate)")
    print("  6. intimate     - Opt-in Zone 4-5 adult anatomy YOLO detector (vagina-v4.2.pt)")
    print("  7. list         - Show status & URLs only")
    print("  0. exit\n")

    choice = input("Enter choice [0-7]: ").strip()
    mapping = {
        "1": "encoders",
        "2": "encoders_4b",
        "3": "detailers",
        "4": "seedvr2",
        "5": "all",
        "6": "intimate",
    }
    if choice == "0" or not choice:
        return 0
    if choice == "7":
        print_catalog(models_dir)
        return 0
    if choice not in mapping:
        print(f"Invalid selection: {choice}", file=sys.stderr)
        return 1

    group = mapping[choice]
    selected = [m for m in MODELS if m.group != "intimate"] if group == "all" else [m for m in MODELS if m.group == group]
    for spec in selected:
        download_file(spec, models_dir, force=force)
    print("\n" + SPECIALIZED_DETECTOR_NOTE)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download shared FLUX.2 encoders/VAE and optional Detailer/SeedVR2 models for ComfyUI-FLUX2-Pro-Studio."
    )
    parser.add_argument(
        "--models-dir",
        type=pathlib.Path,
        default=None,
        help="Path to ComfyUI/models directory (auto-detected by default).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all models, target paths, URLs, and local status without downloading.",
    )
    parser.add_argument(
        "--group",
        choices=["encoders", "encoders_4b", "detailers", "seedvr2", "intimate", "all"],
        default=None,
        help="Download all models in the specified group ('all' downloads all SFW groups; 'intimate' is explicit opt-in).",
    )
    parser.add_argument(
        "--item",
        action="append",
        choices=[m.key for m in MODELS],
        default=None,
        help="Download specific model key(s). Can be repeated.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if the target file already exists.",
    )
    args = parser.parse_args(argv)

    models_dir = args.models_dir.resolve() if args.models_dir else detect_models_dir()

    if args.list:
        print_catalog(models_dir)
        return 0

    if not args.group and not args.item:
        return interactive_select(models_dir, force=args.force)

    targets: list[ModelSpec] = []
    if args.group:
        if args.group == "all":
            targets.extend(m for m in MODELS if m.group != "intimate")
        else:
            targets.extend(m for m in MODELS if m.group == args.group)
    if args.item:
        by_key = {m.key: m for m in MODELS}
        for k in args.item:
            if by_key[k] not in targets:
                targets.append(by_key[k])

    for spec in targets:
        download_file(spec, models_dir, force=args.force)
    print("\n" + SPECIALIZED_DETECTOR_NOTE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
