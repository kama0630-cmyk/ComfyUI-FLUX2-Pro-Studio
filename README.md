# FLUX.2 Klein Pro Studio v2.0

![FLUX.2 Klein Pro Studio v2.0](assets/banner_flux2_v2.png)

**Drag the camera. Drag the light. Generate.**

A ComfyUI workflow for FLUX.2 Klein, for portraits, landscapes, products, and painted styles.

## New in v2.0

- **3D camera and light stage:** set the angle, lighting, and gaze with your mouse, and the workflow adds the wording to your prompt.
- **9B and 4B in one file:** switch models with one button.
- **10 steps or 4 steps:** choose more texture or more speed.
- **One-click refine:** pick face, eyes, hands, or feet, then Light, Normal, or Strong.
- **Outpaint:** extend an image in any direction.

Image references, inpainting, LoRAs, and 2K output are still here. The v1.0 workflows are also in the `workflows` folder.

## Install

1. Search for `FLUX.2 Klein Pro Studio` in ComfyUI-Manager, or install from [Comfy Registry](https://registry.comfy.org/nodes/flux2-pro-studio) (`comfy node install flux2-pro-studio`).
2. Drop [`FLUX2_Pro_Studio_v2.0.json`](workflows/FLUX2_Pro_Studio_v2.0.json) onto ComfyUI and click **Install Missing Custom Nodes**.
3. Download one model set below, then restart ComfyUI.

**Required node packs:** [rgthree-comfy](https://github.com/rgthree/rgthree-comfy) and [ComfyUI-KJNodes](https://github.com/kijai/ComfyUI-KJNodes)
**For refine:** [ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) and [Impact-Subpack](https://github.com/ltdrdata/ComfyUI-Impact-Subpack)

## Models

You need the shared VAE and **either** the 9B set or the 4B set.

| Set | File | Folder in `ComfyUI/models/` |
| :--- | :--- | :--- |
| Shared | [`flux2-vae.safetensors`](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/vae/flux2-vae.safetensors) | `vae/` |
| 9B | [`flux-2-klein-9b_int8_convrot.safetensors`](https://huggingface.co/Botoni/Flux-2-Klein-INT8-ConvRot-Collection/resolve/main/transformers/flux-2-klein-9b_int8_convrot.safetensors) | `diffusion_models/` |
| 9B | [`qwen_3_8b_fp8mixed.safetensors`](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/resolve/main/split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors) | `text_encoders/` |
| 4B | [`flux-2-klein-4b.safetensors`](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/diffusion_models/flux-2-klein-4b.safetensors) | `diffusion_models/` |
| 4B | [`qwen_3_4b.safetensors`](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors) | `text_encoders/` |

<details>
<summary><strong>Optional files</strong></summary>

| Used for | File | Folder in `ComfyUI/models/` |
| :--- | :--- | :--- |
| All detailers | [`sam_vit_b_01ec64.pth`](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth) | `sams/` |
| Face | [`face_yolov8m.pt`](https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt) | `ultralytics/bbox/` |
| Eyes | [`Eyeful_v2-Paired.pt`](https://huggingface.co/ashllay/YOLO_Models/resolve/main/bbox/Eyeful_v2-Paired.pt) | `ultralytics/bbox/` |
| Hands | [`hand_yolov8s.pt`](https://huggingface.co/Bingsu/adetailer/resolve/main/hand_yolov8s.pt) | `ultralytics/bbox/` |
| Feet | [`foot-yolov8x-v20.pt`](https://huggingface.co/vladmandic/yolo-detailers/resolve/main/foot-yolov8x-v20.pt) | `ultralytics/bbox/` |
| Custom slot `4-5` (NSFW default, swappable) | [`vagina-v4.2.pt`](https://huggingface.co/kuuroo/U_ltralytics/resolve/main/bbox/vagina-v4.2.pt) | `ultralytics/bbox/` |
| 2K output | [`seedvr2_3b_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors) | `diffusion_models/` |
| 2K output | [`seedvr2_ema_vae_fp16.safetensors`](https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors) | `vae/` |
| Outpaint with 4B | [`LyNiaZ53Tudg0J6sT8Xbx_pytorch_lora_weights_comfy_converted.safetensors`](https://huggingface.co/fal/flux-2-klein-4B-outpaint-lora) | `loras/` |
| Pose Lock with 9B (experimental) | [`depth_control_klein9b_01.safetensors`](https://civitai.com/models/2693012) | `loras/` |

</details>

## Quick Start

1. Write a prompt in `[2-1]`.
2. Set the angle and light in `[2-S]`, or leave the stage off.
3. Run with `[2-6]` on `1. Fast Preview`.
4. Switch to `2. Instant Save` to keep the image as it is, or `3. Polish & Save` to refine it first.

**[Read the full guide](https://dev.to/kama0630cmyk/flux2-klein-pro-studio-v20-guide-today-youre-the-director-4f58)** ([Civitai](https://civitai.com/articles/42745) · [Zenn (JA)](https://zenn.dev/kamaprostudio/articles/flux2-klein-pro-studio-v2-guide)) for tips and troubleshooting.

## License

The workflows and custom nodes are [MIT](LICENSE). No model weights are included, and each download follows its own license. Full component licenses and upstream provenance are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

- **FLUX.2 Klein 9B** and files based on it use the [FLUX Non-Commercial License](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B/blob/main/LICENSE.md). Read it before any commercial use.
- **FLUX.2 Klein 4B** is Apache-2.0.

This is an independent project and is not endorsed by Black Forest Labs.

<details>
<summary><strong>FLUX attribution notice</strong></summary>

This FLUX Model is licensed by Black Forest Labs Inc. under the FLUX Non-Commercial License. Copyright Black Forest Labs Inc. IN NO EVENT SHALL BLACK FOREST LABS INC. BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH USE OF THIS MODEL.

</details>

## Credits

Black Forest Labs, Botoni, ByteDance Seed, Qwen Team, Comfy-Org, rgthree, kijai, ltdrdata, Bingsu, Meta, fal, and gilfoyle0813.

**Kama Pro Studio:** [Civitai](https://civitai.com/models/3079410) · [Comfy Registry](https://registry.comfy.org/nodes/flux2-pro-studio) · [Gallery](https://kama0630-cmyk.github.io/) · [X](https://x.com/kamaprostudio) · [Instagram](https://www.instagram.com/kamaprostudio) · [Pinterest](https://www.pinterest.com/kamaprostudio)
