# Third-Party Notices & Model Provenance

This document records licenses, upstream sources, and attribution notices for models, custom nodes, and code referenced by **ComfyUI-FLUX2-Pro-Studio v2.0** (including the companion v1.0 and GGUF v1.0 workflows in `workflows/`).

> **Zero Bundled Weights**: This repository does **not** redistribute any model weights, LoRAs, checkpoints, or detector files. Users download external files from the original or third-party repositories listed below, and each file remains subject to its own license.

---

## 1. FLUX.2 Klein 9B Models & 9B Derivatives (FLUX Non-Commercial License)

The upstream FLUX.2 Klein 9B base model and derivatives below are subject to the **[FLUX Non-Commercial License](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B/blob/main/LICENSE.md)**. Review the upstream license before any commercial use.

| Component | Filename | Upstream Source | License / Notice |
| :--- | :--- | :--- | :--- |
| **FLUX.2 Klein 9B (INT8 ConvRot)** *(v2.0 default 9B)* | `flux-2-klein-9b_int8_convrot.safetensors` | [Botoni/Flux-2-Klein-INT8-ConvRot-Collection](https://huggingface.co/Botoni/Flux-2-Klein-INT8-ConvRot-Collection) (quantization of [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B)) | **FLUX Non-Commercial License** (stated in the model card for all 9B versions) |
| **FLUX.2 Klein 9B (FP8)** *(v1.0 / optional)* | `flux-2-klein-9b-fp8.safetensors` | [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) | **FLUX Non-Commercial License** |
| **FLUX.2 Klein 9B (GGUF Q6_K)** *(GGUF v1.0 workflow)* | `flux-2-klein-9b-Q6_K.gguf` | [unsloth/FLUX.2-klein-9B-GGUF](https://huggingface.co/unsloth/FLUX.2-klein-9B-GGUF) | **FLUX Non-Commercial License** |
| **Depth Control LoRA for Klein 9B** *(optional experimental Pose Lock)* | `depth_control_klein9b_01.safetensors` | [Civitai #2693012](https://civitai.com/models/2693012) (Actual Depth Control for Klein 9b) | **FLUX Non-Commercial License** (notice shown on the model page; by gilfoyle0813) |

*This project is an independent community workflow and is not endorsed by Black Forest Labs Inc.*

> This FLUX Model is licensed by Black Forest Labs Inc. under the FLUX Non-Commercial License. Copyright Black Forest Labs Inc. IN NO EVENT SHALL BLACK FOREST LABS INC. BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH USE OF THIS MODEL.

---

## 2. Apache-2.0 and Mixed-Label Components

| Component | Filename | Upstream Source | License |
| :--- | :--- | :--- | :--- |
| **FLUX.2 Klein 4B** *(v2.0 optional 4B switch)* | `flux-2-klein-4b.safetensors` | [black-forest-labs/FLUX.2-klein-4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) · [Comfy-Org/Flux-2-Klein-4B](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B) | **Apache-2.0** |
| **FLUX.2 VAE** *(shared)* | `flux2-vae.safetensors` | v2.0: [Comfy-Org/Flux-2-Klein-4B](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B) · v1.0 and GGUF v1.0: [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B) | 4B repo label: **Apache-2.0** · 9B repo label: **FLUX Non-Commercial License** |
| **Qwen3-8B Text Encoder (FP8 mixed)** *(9B set)* | `qwen_3_8b_fp8mixed.safetensors` | [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B) (repackaged from [Qwen/Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B)) | Original model: **Apache-2.0** · Linked repo label: **FLUX Non-Commercial License** |
| **Qwen3-4B Text Encoder** *(4B set)* | `qwen_3_4b.safetensors` | [Qwen/Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) · [Comfy-Org/Flux-2-Klein-4B](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B) | **Apache-2.0** |
| **SeedVR2 3B (INT8 ConvRot)** *(optional 2K output)* | `seedvr2_3b_int8_convrot.safetensors` | [ByteDance-Seed/SeedVR2-3B](https://huggingface.co/ByteDance-Seed/SeedVR2-3B) · [Comfy-Org/SeedVR2](https://huggingface.co/Comfy-Org/SeedVR2) | **Apache-2.0** |
| **SeedVR2 EMA VAE (FP16)** *(optional 2K output)* | `seedvr2_ema_vae_fp16.safetensors` | [ByteDance-Seed/SeedVR2-3B](https://huggingface.co/ByteDance-Seed/SeedVR2-3B) · [Comfy-Org/SeedVR2](https://huggingface.co/Comfy-Org/SeedVR2) | **Apache-2.0** |
| **FLUX.2 Klein 4B Outpaint LoRA** *(optional, 4B outpaint)* | `LyNiaZ53Tudg0J6sT8Xbx_pytorch_lora_weights_comfy_converted.safetensors` | [fal/flux-2-klein-4B-outpaint-lora](https://huggingface.co/fal/flux-2-klein-4B-outpaint-lora) | **Apache-2.0** |
| **Segment Anything (SAM ViT-B)** *(optional detailers)* | `sam_vit_b_01ec64.pth` | [facebookresearch/segment-anything](https://github.com/facebookresearch/segment-anything) | **Apache-2.0** |
| **ComfyUI-GGUF** *(GGUF v1.0 workflow only)* | custom node pack | [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) | **Apache-2.0** |

---

## 3. Optional Detailer Detectors (Ultralytics YOLO / Opt-In Caution)

All detector slots are bypassed by default in `FLUX2_Pro_Studio_v2.0.json` and loaded only when enabled by the user. Running Ultralytics YOLO detectors via `ComfyUI-Impact-Subpack` invokes **AGPL-3.0** ecosystem dependencies (`ultralytics/ultralytics`). Users enabling these optional slots are responsible for reviewing license compliance for their use case.

| Component | Filename | Upstream Source | License / Notice |
| :--- | :--- | :--- | :--- |
| **Face Detector (YOLOv8m)** | `face_yolov8m.pt` | [Bingsu/adetailer](https://huggingface.co/Bingsu/adetailer) | HF repo card: **Apache-2.0** (runtime via `Impact-Subpack`/YOLOv8: **AGPL-3.0** caution) |
| **Hands Detector (YOLOv8s)** | `hand_yolov8s.pt` | [Bingsu/adetailer](https://huggingface.co/Bingsu/adetailer) | HF repo card: **Apache-2.0** (runtime via `Impact-Subpack`/YOLOv8: **AGPL-3.0** caution) |
| **Eyes Detector (Paired)** | `Eyeful_v2-Paired.pt` | [ashllay/YOLO_Models](https://huggingface.co/ashllay/YOLO_Models) | **Not verified** (no license field on HF repo card; YOLOv8 **AGPL-3.0** runtime caution) |
| **Feet Detector (YOLOv8x)** | `foot-yolov8x-v20.pt` | [vladmandic/yolo-detailers](https://huggingface.co/vladmandic/yolo-detailers) | **Not verified** (no license field on HF repo card; YOLOv8 **AGPL-3.0** runtime caution) |
| **Custom Slot 4-5 Detector** *(opt-in, bypassed by default)* | `vagina-v4.2.pt` | [kuuroo/U_ltralytics](https://huggingface.co/kuuroo/U_ltralytics) | **Not verified** (no license field on HF repo card; opt-in user responsibility, YOLOv8 **AGPL-3.0** runtime caution) |

---

## 4. External Custom Node Packs & Ecosystem

| Package | Upstream Source | License |
| :--- | :--- | :--- |
| **ComfyUI** | [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) | **GPL-3.0** |
| **rgthree-comfy** | [rgthree/rgthree-comfy](https://github.com/rgthree/rgthree-comfy) | **MIT** |
| **ComfyUI-KJNodes** | [kijai/ComfyUI-KJNodes](https://github.com/kijai/ComfyUI-KJNodes) | **GPL-3.0** |
| **ComfyUI-Impact-Pack** *(optional refine)* | [ltdrdata/ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) | **GPL-3.0** |
| **ComfyUI-Impact-Subpack** *(optional refine)* | [ltdrdata/ComfyUI-Impact-Subpack](https://github.com/ltdrdata/ComfyUI-Impact-Subpack) | **AGPL-3.0** |
| **NumPy** (`numpy`, `requirements.txt`) | [numpy/numpy](https://github.com/numpy/numpy) | **BSD-3-Clause** |
| **OpenCV Python Headless** (`opencv-python-headless`, `requirements.txt`) | [opencv/opencv-python](https://github.com/opencv/opencv-python) | **Apache-2.0** |

---

## 5. Original Studio Code Inside This Repository (MIT)

The files below are released by Kama Pro Studio under the **[MIT License](LICENSE)**.

- `__init__.py`
- `flux2_v2_modules.py` (`Flux2StudioDepthMannequin3D`, `Flux2Studio3DStage`, `Flux2StudioOutpaintPrep`, `Flux2StudioOutpaintComposite`)
- `studio_controllers.py` (mode switching, resolution presets, preview/polish switching, save gate, Detail Daemon curve patching, Seed Variance, lightweight cleanup, optional routing)
- `sage_fallback.py` (runtime wrapper for optional `PathchSageAttentionKJ` fallback when `sageattention` is absent)
- `download_optional_models.py` (optional model downloader helper)
- `web/flux2_studio_cockpit.js` (frontend cockpit UI)
- `workflows/FLUX2_Pro_Studio_v2.0.json`, `workflows/FLUX2_Pro_Studio_v1.0.json`, `workflows/FLUX2_Pro_Studio_GGUF_v1.0.json`

**Acknowledgements**

- `Flux2StudioDetailDaemonPatcher` follows the Detail Daemon approach from [Jonseed/ComfyUI-Detail-Daemon](https://github.com/Jonseed/ComfyUI-Detail-Daemon) (MIT, Copyright (c) 2024 Jonseed).
- `Flux2StudioSeedVariance` is related in concept to [ChangeTheConstants/SeedVarianceEnhancer](https://github.com/ChangeTheConstants/SeedVarianceEnhancer) (MIT No Attribution).
