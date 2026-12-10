# FLUX.2 Klein Pro Studio — 3-Slot ReferenceLatent, SeedVR2 2K & LED Cockpit

> **v1.0.0 Release** — Works on **any FLUX.2 Klein 9B-capable GPU** (**8GB–12GB+ VRAM**; FP8, BF16, and GGUF Q4–Q8 supported). Includes both **`.safetensors` (`FLUX2_Pro_Studio_v1.0.json`)** and **`GGUF` (`FLUX2_Pro_Studio_GGUF_v1.0.json`)** editions on a clean **74-node / 15-group** cockpit with **4 In-Canvas Scrollbooks**, **`properties.models` 1-click auto-download**, and bypassed optional zones so first runs work with **zero errors**.  
> **Verification Environment:** Tested and verified on **NVIDIA RTX 3080 Ti (12GB VRAM)**.

![FLUX.2 Klein Pro Studio V1.0](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/main/assets/banner_flux2_pro_studio.png)

---

## Visual Quick-Start (Zero-Error Setup in 3 Clicks)

Drop [`FLUX2_Pro_Studio_v1.0.json`](https://github.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/blob/main/workflows/FLUX2_Pro_Studio_v1.0.json) (or [`FLUX2_Pro_Studio_GGUF_v1.0.json`](https://github.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/blob/main/workflows/FLUX2_Pro_Studio_GGUF_v1.0.json)) onto ComfyUI, click **Install Missing Custom Nodes**, and click **Queue Prompt**:

![Visual Quick-Start Cheat Sheet](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/main/assets/showcase_3_visual_quickstart.png)

* **Using Your Own FLUX.2 Klein 9B Checkpoint, GGUF, Encoder, or LoRAs?** Default models (`flux-2-klein-9b-fp8.safetensors` — note: BFL's official FP8 repo is Hugging Face gated and requires license acceptance; or use open `flux-2-klein-9b-Q6_K.gguf` / any Klein 9B checkpoint) are **NOT mandatory** — close (`×`) the Missing Models popup anytime, pick your own model in `[1-1]`, pick any Qwen3-8B `flux2` encoder in `[1-4]`, and drop your own LoRAs into empty `[1-8] Power Lora Loader`.
* **1-Click LED Cockpit UI (`flux2_studio_cockpit.js`)**: LED mode buttons, clickable aspect-ratio cards, `T2I/I2I/Inpaint` switcher (auto-enabling I2I/Inpaint loaders when activated), and `[2-7]` 11-switch central control.
* **Turbo vs. Base Tuning**: Tuned by default for distilled **Klein 9B Turbo** (`10 steps / CFG 1.8 / euler / simple`). For **Klein 9B Base**, raise `[2-8] KSampler` to `20–25 steps / CFG 3.5–4.0`.

---

## How & When to Use Every Switch (`[2-7] WHICH` × `[2-6] WHEN`)

1. **Step 1 — Draft Fast (`1: [Fast Preview]`):** Keep **`🎲 [1-B] Seed Variance` ON** (and `R-x`/`4-x`/`5-x` OFF for T2I) to roll diverse Stage 1 drafts into `[3-1]` without cluttering `output/`.
2. **Step 2 — Instant Save (`2: [Instant Save]`):** Draft looks great as-is? Switch `[2-6]` to Mode 2 and click Queue once → saves in **`0.00s`**.
3. **Step 3 — Super-Sample & 2K Polish (`3: [Polish & Save]`):** Enable **`🚀 [5-1] SeedVR2 AI Restoration`** alone for **1.0x super-sampling (`~8.5s`)**, or enable **`5-1 + 5-2`** together to keep full **2K (`1792×2304`)** output. Toggle **`[4-1..4-5]`** ON only if small regions on full-body shots need selective cleanup.
4. **Step 4 — External Image (`4: [External Image]`):** Load any photo in `[2-5]`, toggle desired `[4-x]`/`[5-x]` zones **ON** in `[2-7]`, and run Mode 4.

> **💡 Preview Storage & Accidental Skip Rescue Tip (`ComfyUI/temp/`):**  
> `Mode 1` keeps `ComfyUI/output/` spotless by caching in RAM and saving temporary PNGs only to **`ComfyUI/temp/`**. **Forgot to click Save before rolling the next seed? Do NOT restart ComfyUI yet!** Your previous `Mode 1` preview PNGs remain safely inside **`ComfyUI/temp/`** until ComfyUI restarts.

---

## Key Features in V1.0

### 1. 3-Slot Bidirectional `ReferenceLatent` Rail (`[R-1 ~ R-3]`) — LoRA-Free Identity & Outfit Transfer
* **`R-1` (Main Face Lock `image 1`) + `R-2` (Outfit / 2nd Character / Prop `image 2`) + `R-3` (Background / Pose `image 3`)**: All start bypassed (`OFF`) for zero-error Pure T2I, and auto-number in order as you enable them in `[2-7]`.
* **3-Branch Bus Isolation:** `KSampler` receives `Seed Variance` + `R-1..R-3`; `Zone 4-1/4-2` (Face & Eyes) receive **only `R-1`** via `[R-1f]` so outfits/backgrounds never bleed; `Zone 4-3..4-5` receive **text-only clean prompts**.

![3-Slot ReferenceLatent Identity Lock & Outfit Transfer Proof](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/main/assets/showcase_2_ref_identity_and_outfit.png)

### 2. Unified `SeedVR2 3B INT8` (`5-1` 1.0x Super-Sampling / `5-2` 2K) + `DetailDaemon` Isolation
* **`DetailDaemon` (`[1-3]`, `0.12`)** is wired exclusively to Stage 1 `KSampler` and automatically excluded from `Zone 4-1..4-5` detailers to keep close-up skin smooth and blemish-free.
* **`5-1` (`SeedVR2 3B INT8`, `768/64` tiled)** restores micro-detail and scales back to `1.0x` (~8.5s) by default, or keeps full **`1792×2304` 2K** when **`5-2`** is enabled alongside it.
* **`[4-1..4-5]` Selective Detailers**: Five bypass-ready `FaceDetailer` slots (Face, Eyes, Hands, Feet, plus an optional customizable slot in `4-5` that ships bypassed by default for zero-error SFW use).

![Stage 1 Draft vs SeedVR2 1.0x Super-Sampling vs 2K Proof](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio/main/assets/showcase_1_seedvr2_supersampling.png)

---

## Installation & 1-Command Model Downloader (GitHub)

* **ComfyUI-Manager / Comfy Registry**: Search **`FLUX.2 Klein Pro Studio`** or run `comfy node install flux2-pro-studio`.
* **Required / Optional Packs**: `rgthree-comfy`, `ComfyUI-KJNodes` *(required)*; optional: `ComfyUI-Impact-Pack` + `Subpack`, `ComfyUI-GGUF` *(GGUF edition)*.
* **1-Click Models + GitHub Downloader**: Both JSONs embed `properties.models` across all **11 model/YOLO loaders** for ComfyUI's built-in Missing Models popup, or grab `download_optional_models.py` on GitHub (`--group encoders`, `--group detailers`, `--group seedvr2`, `--group all`).

MIT License — https://github.com/kama0630-cmyk/ComfyUI-FLUX2-Pro-Studio

---

> ☕ **Support Kama Pro Studio:** If these free open-source workflows save you time, you can buy me a coffee at [**ko-fi.com/kamaprostudio**](https://ko-fi.com/kamaprostudio) or follow release updates and 2K previews on X [**@kamaprostudio**](https://x.com/kamaprostudio) — thank you for your support!
