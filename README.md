# ComfyUI-FLUX2-Pro-Studio

![FLUX.2 Klein Pro Studio V1.0](assets/banner_flux2_pro_studio.png)

An integrated, model-agnostic ComfyUI studio rig, **1-Click LED Cockpit UI**, and native node pack for **FLUX.2 Klein 9B** — supporting `.safetensors` FP8/BF16 models via [`workflows/FLUX2_Pro_Studio_v1.0.json`](workflows/FLUX2_Pro_Studio_v1.0.json) and quantized `.gguf` Q4–Q8 models via [`workflows/FLUX2_Pro_Studio_GGUF_v1.0.json`](workflows/FLUX2_Pro_Studio_GGUF_v1.0.json).

Built on a symmetrical **5-Row, 15-Group, 74-Node** studio layout with **4 In-Canvas Markdown Scrollbooks**, **3-Slot Bidirectional `ReferenceLatent` Rail (`R-1..R-3`)** for LoRA-free Face Lock, Outfit Transfer, and Multi-Subject Framing, **built-in `Seed Variance [1-B]`**, **3-Branch Bus Conditioning (`DetailDaemon` isolated from Zones 4-1..4-5)**, **4-Stage Fast Preview & Selective Polish**, and **Unified `SeedVR2 3B INT8` 1.0x Super-Sampling / 2K AI Restoration (`5-1 / 5-2`)** — plus embedded **`properties.models` 1-click auto-download links** so first runs execute with zero errors.

> **Model-Agnostic Rig:** Supports **FP8, BF16, and quantized GGUF (Q4–Q8)** FLUX.2 Klein 9B checkpoints. Reference rails (`R-1..R-3`), Detailers (`4-1..4-5`), and SeedVR2 (`5-1/5-2`) start **bypassed by default** for fast, zero-error first runs.

## Visual Quick-Start (Zero-Error Setup in 3 Clicks)

![Visual Quick-Start Cheat Sheet](assets/showcase_3_visual_quickstart.png)

---

## 1. Key Capabilities in V1.0

1. **3-Slot Bidirectional `ReferenceLatent` Rail (`R-1..R-3`) — LoRA-Free Face Lock & Outfit Transfer**
   - All 3 reference rails start **bypassed (OFF)** so Stage 1 Pure T2I works with zero inputs. Toggle any slot ON in `[2-7]` and reference them in order (`image 1`, `image 2`, `image 3`).
   - **Symmetric Pos+Neg Sync + Dedicated `[R-1f]` Branch:** Each active rail encodes at 1.0MP and injects into both Positive and Negative conditioning, while `[R-1f]` passes **only `R-1` + clean prompt** to `Zone 4-1/4-2` (Face & Eyes) so `R-2` outfits/props never bleed into facial detailers.
   - `Zone 4-3..4-5` (Hands, Feet, Custom Anatomy) receive **clean text-only conditioning** with zero reference bleed.

![3-Slot ReferenceLatent Identity Lock & Outfit Transfer Proof](assets/showcase_2_ref_identity_and_outfit.png)

2. **Unified `SeedVR2 3B INT8` (`5-1` 1.0x Super-Sampling & `5-2` 2K Promote) + `DetailDaemon` Isolation**
   - **`5-1` ON alone (~8.5s):** Runs 1-step SeedVR2 3B INT8 restoration (`768/64` tiled) at 2x resolution and downscales back to `1.0x` for razor-sharp pores, eyes, and clean fabric without upscaling bloat.
   - **`5-1` + `5-2` ON together:** Preserves the full **2K (`1792×2304`)** CIELAB color-locked output (`5-2` safely falls through without errors even if `5-1` is OFF).
   - **`[1-3]` Flow-Matching `DetailDaemon` (`0.12`):** Applied **only** to Stage 1 `KSampler` and automatically excluded from `Zone 4-1..4-5` detailers to prevent over-sharpening speckles.

![Stage 1 Draft vs SeedVR2 1.0x Super-Sampling vs 2K Proof](assets/showcase_1_seedvr2_supersampling.png)

3. **Built-in `Seed Variance [1-B]` & 1-Click LED Cockpit UI (`web/flux2_studio_cockpit.js`)**
   - `Flux2StudioSeedVariance` (default **ON**, `0.35 / 75%`) diversifies pose and framing on distilled FLUX.2 Klein Turbo checkpoints without external nodes.
   - Interactive LED mode buttons (`1. Fast Preview`, `2. Instant Save`, `3. Polish & Save`, `4. External Image`), clickable aspect-ratio cards, `T2I / I2I / Inpaint` switcher (auto-unbypassing `#12/#13/#14` when activated), and 4 scroll-guarded Scrollbooks.

---

## 2. Installation (1-Click Missing Nodes & Missing Models)

### Option 1 — ComfyUI-Manager / Comfy Registry (1-Click, Recommended)
1. **Nodes (1-Click)**: Search for **`FLUX.2 Klein Pro Studio`** in ComfyUI-Manager, or drop [`workflows/FLUX2_Pro_Studio_v1.0.json`](workflows/FLUX2_Pro_Studio_v1.0.json) (or [`FLUX2_Pro_Studio_GGUF_v1.0.json`](workflows/FLUX2_Pro_Studio_GGUF_v1.0.json)) onto ComfyUI and click **`Install Missing Custom Nodes`**.
2. **Or via Comfy CLI**: `comfy node install flux2-pro-studio`

### Option 2 — Manual `git clone`
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio.git
cd ComfyUI-FLUX2-Pro-Studio
pip install -r requirements.txt
```

### Required & Optional Community Node Packs
| Custom Node Pack | Repository | Required? | Purpose in Workflow |
| :--- | :--- | :---: | :--- |
| **rgthree-comfy** | https://github.com/rgthree/rgthree-comfy | **Yes** | `Power Lora Loader`, `Fast Groups Bypasser`, `Context`, `Image Comparer` |
| **ComfyUI-KJNodes** | https://github.com/kijai/ComfyUI-KJNodes | **Yes** | `PathchSageAttentionKJ` (with built-in automatic fallback if `sageattention` is absent) |
| **ComfyUI-Impact-Pack** + **Impact-Subpack** | https://github.com/ltdrdata/ComfyUI-Impact-Pack & https://github.com/ltdrdata/ComfyUI-Impact-Subpack | Optional *(4-1..4-5)* | `FaceDetailer`, `SAMLoader`, `UltralyticsDetectorProvider` |
| **ComfyUI-GGUF** | https://github.com/city96/ComfyUI-GGUF | Optional *(GGUF edition)* | `UnetLoaderGGUF` for `FLUX2_Pro_Studio_GGUF_v1.0.json` |

---

## 3. Models, 1-Click Auto-Download & Using Your Own Models / LoRAs

**1-Click Auto-Download + In-Canvas Links:** Both workflow JSONs embed verified `properties.models` metadata on every loader so dropping the JSON onto ComfyUI triggers the built-in **Missing Models** downloader automatically.

> **Already Using Your Own FLUX.2 Klein 9B Checkpoint, Fine-Tune, GGUF, or Uncensored Encoder?**  
> Reference defaults (`flux-2-klein-9b-fp8.safetensors` / `flux-2-klein-9b-Q6_K.gguf` and `qwen_3_8b_fp8mixed.safetensors`) are **NEVER mandatory** — close (`×`) the Missing Models popup and swap freely:
> * **Turbo vs. Base Models:** Tuned by default for distilled **Klein 9B Turbo** (`10 steps, CFG 1.8, euler / simple`). For **Klein 9B Base** checkpoints, raise `[2-8] KSampler` to `20–25 steps, CFG 3.5–4.0`.
> * **Custom `.safetensors` / `.gguf` / Text Encoders:** Pick any Klein 9B diffusion model in `[1-1]` and any Qwen3-8B `flux2` encoder (including community uncensored/heretic FP8 builds) in `[1-4]`.
> * **Custom LoRAs:** **`[1-8]` Power Lora Loader** ships **100% empty** — drop in style/pose/detail LoRAs anytime (character identity LoRAs are not required thanks to `R-1..R-3`).
> * **Bypassed Modules Stay Error-Free:** `R-1..R-3`, `4-1..4-5`, `5-1`, `5-2`, and `#12/#13/#14` I2I/Inpaint encoders start bypassed so missing optional files never block generation.

### Direct Download Table & 1-Command Script
| Group / Zone | Model File | Target Folder (`ComfyUI/models/...`) | Direct Official Source |
| :---: | :--- | :--- | :--- |
| **Required (`encoders`)** | `qwen_3_8b_fp8mixed.safetensors` | `text_encoders/` | [Download Qwen3-8B FP8 (Comfy-Org)](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/resolve/main/split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors) |
| **Required (`encoders`)** | `flux2-vae.safetensors` | `vae/` | [Download FLUX.2 VAE (Comfy-Org)](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/resolve/main/split_files/vae/flux2-vae.safetensors) |
| **Default Checkpoint** | `flux-2-klein-9b-fp8.safetensors` *(or any Klein 9B)* | `diffusion_models/` | [FLUX.2-klein-9b-fp8 (BFL, HF login/gated)](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8/resolve/main/flux-2-klein-9b-fp8.safetensors) |
| **Default GGUF** | `flux-2-klein-9b-Q6_K.gguf` *(GGUF edition)* | `unet/` | [Download Klein 9B Q6_K GGUF (Unsloth)](https://huggingface.co/unsloth/FLUX.2-klein-9B-GGUF/resolve/main/flux-2-klein-9b-Q6_K.gguf) |
| **Optional `4-1..4-4`** | `sam_vit_b_01ec64.pth`, `face_yolov8m.pt`, `Eyeful_v2-Paired.pt`, `hand_yolov8s.pt`, `foot-yolov8x-v20.pt` | `sams/`, `ultralytics/bbox/` | [SAM ViT-B](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth) · [face_yolov8m](https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt) · [Eyeful_v2-Paired](https://huggingface.co/ashllay/YOLO_Models/resolve/main/bbox/Eyeful_v2-Paired.pt) · [hand_yolov8s](https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt) · [foot-yolov8x-v20](https://huggingface.co/vladmandic/yolo-detailers/resolve/main/foot-yolov8x-v20.pt) |
| **Optional `4-5` (NSFW)** | `vagina-v4.2.pt` *(or any chest/body/intimate YOLO `.pt`)* | `ultralytics/bbox/` | [vagina-v4.2.pt (kuuroo)](https://huggingface.co/kuuroo/U_ltralytics/resolve/main/bbox/vagina-v4.2.pt) |
| **Optional `5-1 / 5-2`** | `seedvr2_3b_int8_convrot.safetensors` + `seedvr2_ema_vae_fp16.safetensors` | `diffusion_models/` + `vae/` | [SeedVR2 3B INT8](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors) · [SeedVR2 EMA VAE](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors) |

```bash
# Optional 1-command CLI downloader (from GitHub repo; excluded from Registry ZIP via .comfyignore)
python download_optional_models.py --list
python download_optional_models.py --group encoders    # qwen_3_8b_fp8mixed + flux2-vae
python download_optional_models.py --group detailers   # SAM ViT-B + Face, Eyeful Eyes, Hands, Feet YOLO
python download_optional_models.py --group seedvr2     # SeedVR2 3B INT8 + EMA VAE (Zone 5-1/5-2)
python download_optional_models.py --group all         # All 9 core/SFW models above
python download_optional_models.py --group intimate    # Opt-in Zone 4-5 NSFW anatomy detector (vagina-v4.2.pt)
```

---

## 4. Complete Beginner Step-by-Step Guide (The Golden 2-Switch Rule)

* **`[2-7] Selective Zone ON/OFF`** chooses **WHICH** tools are active (11 switches: `1-B`, `R-1..R-3`, `4-1..4-5`, `5-1`, `5-2`).
* **`[2-6] 4-Stage Master Switch`** chooses **WHEN** to run Stage 1 vs. Saving vs. Polishing.

| Step | What You Do | `[2-6]` Mode | `[2-7]` Switches | Speed / Result |
| :---: | :--- | :--- | :--- | :--- |
| **1. Roll Drafts** | Type natural-language prompt in `[2-1]` (no `(tag:1.4)` weights), click **Queue Prompt** | `1: [Fast Preview]` | `1-B Seed Variance` **ON** *(all `R-x`/`4-x`/`5-x` OFF for T2I)* | **~27s T2I** (`~51s` with `R-1`) — Preview in `[3-1]`, keeps `output/` clean |
| **2. Keep As-Is** | Draft looks great already? Save without re-sampling | `2: [Instant Save]` | Same as Step 1 | **0.00s** — Saves RAM draft directly to `ComfyUI/output/` |
| **3. Polish / 2K** | Upgrade pores, lighting, or 2K resolution | `3: [Polish & Save]` | Toggle **`5-1 SeedVR2`** ON *(add `5-2` for 2K; add `4-x` only if small regions need cleanup)* | **0.00s Stage 1 skip** → `~8.5s` 1.0x Super-Sampling (or 2K) + A/B slider in `[3-3]` |
| **4. Fix Any Photo** | Load image in `[2-5]` and polish enabled zones | `4: [External Image]` | Toggle desired **`4-x`** / **`5-x`** zones **ON** | **0.00s Stage 1 skip** → Polishes your image and saves to `output/` |

---

## 5. Included Custom Nodes (`9 Flux2Studio*` + LED Cockpit JS)

All 9 nodes use independent `Flux2Studio*` IDs (zero collision with `ZImage`, `Krea2`, `SDXL`, `FLUX`, or `Wan22` packs):
* `Flux2StudioModeSwitch` — Lazy `T2I / I2I / Inpaint` router
* `Flux2StudioResolutionSelector` — 13 golden-ratio presets + custom size (`128ch` FLUX.2 latent)
* `Flux2StudioPreviewPolishSwitch` — 4-stage Fast Preview / Instant Save / Polish / External Image router
* `Flux2StudioFinalSaveGate` — Lazy output gate for `SaveImage` & A/B Comparer
* `Flux2StudioDetailDaemonPatcher` — Flow-Matching (`0..1`) Detail Daemon sigma curve patcher
* `Flux2StudioQualityMaster` — Soft blend, fabric sharpen, and optical sensor grain finisher
* `Flux2StudioVRAMCleanup` — Built-in pass-through VRAM cleaner between stages
* `Flux2StudioSeedVariance` — Conditioning token diversity injector to break Turbo collapse
* `Flux2StudioOptionalRoute` — Bypass-safe branch router for `[5-1 / 5-2]` SeedVR2

## Credits & License
Built upon open-source work by **Black Forest Labs** (FLUX.2 Klein 9B), **ByteDance Seed** (SeedVR2), **Qwen Team**, **comfyanonymous**, **Comfy-Org**, **unsloth**, **city96**, **rgthree**, **ltdrdata**, **kijai**, **Bingsu**, and **Meta** (SAM).  
MIT License — see [LICENSE](LICENSE).

---

## Official Gallery & Community - Kama Pro Studio
> 🏛️ **Official 2K Artbook Gallery:** Browse and download 2K visual artbooks and wallpapers directly at [**kama0630-cmyk.github.io**](https://kama0630-cmyk.github.io/)
>
> 📣 **Follow Updates:** [**@kamaprostudio**](https://x.com/kamaprostudio) on X · [Instagram](https://www.instagram.com/kamaprostudio) · [Pinterest](https://www.pinterest.com/kamaprostudio)  
> ☕ **Optional Support:** If these open-source workflows save you time, you can optionally support the studio at [**ko-fi.com/kamaprostudio**](https://ko-fi.com/kamaprostudio).
