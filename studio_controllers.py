"""Core studio controllers for ComfyUI-FLUX2-Pro-Studio.

Provides 3-mode T2I/I2I/Inpaint lazy switching, 13-preset resolution selection,
4-stage Fast Preview & Selective Polish switching with RAM caching,
lazy final save gating, Flow-Matching Detail Daemon sigma curve patching,
post-refiner finishing, lightweight built-in VRAM cleanup, conditioning
Seed Variance diversity enhancer, and optional branch routing.
"""

from __future__ import annotations

import gc
import logging
import math

from comfy_execution.graph_utils import ExecutionBlocker

LOGGER = logging.getLogger("Flux2ProStudio")


class Flux2StudioModeSwitch:
    """4-Mode Master Switch using lazy evaluation:
    - 1: T2I -> Empty FLUX.2 latent, Denoise 1.0 (0s skip I2I, Inpaint & Outpaint)
    - 2: I2I -> Encoded latent from LoadImage, Denoise i2i_denoise (0s skip others)
    - 3: Inpaint -> Inpaint latent from LoadImage + Mask, Denoise 1.0 (0s skip others)
    - 4: Outpaint -> Canvas expand latent from Flux2StudioOutpaintPrep, Denoise 1.0 (0s skip others)
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ([
                    "1: [T2I] New Generation (Empty Canvas)",
                    "2: [I2I] Image Remix (From LoadImage)",
                    "3: [Inpaint] Mask Inpainting (From LoadImage + Mask)",
                    "4: [Outpaint] Canvas Expand (From LoadImage)",
                ], {"default": "1: [T2I] New Generation (Empty Canvas)"}),
                "i2i_denoise": ("FLOAT", {"default": 0.65, "min": 0.05, "max": 1.0, "step": 0.05}),
            },
            "optional": {
                "empty_latent": ("LATENT", {"lazy": True}),
                "i2i_latent": ("LATENT", {"lazy": True}),
                "inpaint_latent": ("LATENT", {"lazy": True}),
                "outpaint_latent": ("LATENT", {"lazy": True}),
                "outpaint_direction": (["Right", "Left", "Top", "Bottom", "All"], {"default": "Right"}),
                "outpaint_size": (["25%", "50%"], {"default": "50%"}),
            },
        }

    RETURN_TYPES = ("LATENT", "FLOAT")
    RETURN_NAMES = ("latent", "denoise")
    FUNCTION = "switch"
    CATEGORY = "FLUX.2 Pro Studio"

    def check_lazy_status(
        self,
        mode,
        i2i_denoise,
        empty_latent=None,
        i2i_latent=None,
        inpaint_latent=None,
        outpaint_latent=None,
        outpaint_direction="Right",
        outpaint_size="50%",
    ):
        m = str(mode)
        if m.startswith("1:"):
            return ["empty_latent"]
        if m.startswith("2:"):
            return ["i2i_latent"]
        if m.startswith("3:"):
            return ["inpaint_latent"]
        return ["outpaint_latent"]

    def switch(
        self,
        mode,
        i2i_denoise,
        empty_latent=None,
        i2i_latent=None,
        inpaint_latent=None,
        outpaint_latent=None,
        outpaint_direction="Right",
        outpaint_size="50%",
    ):
        m = str(mode)
        if m.startswith("1:"):
            if empty_latent is None:
                raise ValueError("[FLUX.2 Mode Switch] empty_latent must be connected.")
            return (empty_latent, 1.0)
        if m.startswith("2:"):
            if i2i_latent is None:
                raise ValueError("[FLUX.2 Mode Switch] i2i_latent must be connected.")
            return (i2i_latent, float(i2i_denoise))
        if m.startswith("3:"):
            if inpaint_latent is None:
                raise ValueError("[FLUX.2 Mode Switch] inpaint_latent must be connected.")
            return (inpaint_latent, 1.0)
        if outpaint_latent is None:
            raise ValueError("[FLUX.2 Mode Switch] outpaint_latent must be connected.")
        return (outpaint_latent, 1.0)


class Flux2StudioResolutionSelector:
    """One-click 13-preset resolution selector + custom width/height override."""

    PRESETS = {
        "Portrait 3:4 (896 x 1152)": (896, 1152),
        "Slim Vertical 9:16 (832 x 1216)": (832, 1216),
        "Full-Body Sheet 2:3 (896 x 1344)": (896, 1344),
        "Master Full-Body 2:3 (960 x 1440)": (960, 1440),
        "Tall Vertical 9:16 (768 x 1344)": (768, 1344),
        "Large Portrait 3:4 (1024 x 1344)": (1024, 1344),
        "Square 1:1 (1024 x 1024)": (1024, 1024),
        "Landscape 4:3 (1152 x 896)": (1152, 896),
        "Wide 3:2 (1216 x 832)": (1216, 832),
        "Large Landscape 4:3 (1344 x 1024)": (1344, 1024),
        "Cinematic 16:9 (1344 x 768)": (1344, 768),
        "Ultrawide 21:9 (1536 x 640)": (1536, 640),
        "Super Banner 4:1 (1600 x 400)": (1600, 400),
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "preset": (
                    list(cls.PRESETS.keys()) + ["Custom (use custom_width / custom_height)"],
                    {"default": "Portrait 3:4 (896 x 1152)"},
                ),
                "custom_width": ("INT", {"default": 896, "min": 256, "max": 4096, "step": 16}),
                "custom_height": ("INT", {"default": 1152, "min": 256, "max": 4096, "step": 16}),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 16, "step": 1}),
            }
        }

    RETURN_TYPES = ("LATENT", "INT", "INT")
    RETURN_NAMES = ("LATENT", "width", "height")
    FUNCTION = "generate"
    CATEGORY = "FLUX.2 Pro Studio"

    def generate(self, preset, custom_width=896, custom_height=1152, batch_size=1):
        if "Custom" in str(preset) or preset not in self.PRESETS:
            w, h = custom_width, custom_height
        else:
            w, h = self.PRESETS[preset]

        w = max(256, (int(w) // 16) * 16)
        h = max(256, (int(h) // 16) * 16)

        import torch

        latent = torch.zeros([int(batch_size), 128, h // 16, w // 16], device="cpu")
        return ({"samples": latent}, w, h)


class Flux2StudioPreviewPolishSwitch:
    """4-Stage Fast Preview & Selective Polish Master Switch:
    - 1: Fast Preview -> Runs Stage 1 KSampler, caches image in RAM, blocks downstream detailers & save
    - 2: Instant Save -> 0s skips Stage 1 & all detailers/upscale, saves cached Stage 1 preview
    - 3: Polish & Save -> 0s skips Stage 1, routes cached preview through enabled detailers/upscaler
    - 4: External Image -> 0s skips Stage 1, routes LoadImage through enabled detailers/upscaler
    """

    _cached_image = None
    _last_mode = 1

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": ([
                    "1: [Fast Preview] Draft Roll (Skip Detailers & Save)",
                    "2: [Instant Save] Save Last Preview Directly (0s Skip)",
                    "3: [Polish & Save] Run Enabled Detailers/Upscale on Last Preview",
                    "4: [External Image] Run Enabled Detailers/Upscale on LoadImage",
                ], {"default": "1: [Fast Preview] Draft Roll (Skip Detailers & Save)"}),
            },
            "optional": {
                "live_preview_image": ("IMAGE", {"lazy": True}),
                "external_file_image": ("IMAGE", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "IMAGE")
    RETURN_NAMES = ("image_for_step2", "preview_for_step1", "direct_save_image")
    FUNCTION = "switch"
    CATEGORY = "FLUX.2 Pro Studio"

    @classmethod
    def IS_CHANGED(cls, mode, live_preview_image=None, external_file_image=None):
        return float("NaN")

    def check_lazy_status(self, mode, live_preview_image=None, external_file_image=None):
        m = str(mode)
        if m.startswith("1"):
            return ["live_preview_image"] if live_preview_image is None else []
        if m.startswith("4"):
            return ["external_file_image"] if external_file_image is None else []
        return []

    def switch(self, mode, live_preview_image=None, external_file_image=None):
        m = str(mode)
        if m.startswith("1"):
            Flux2StudioPreviewPolishSwitch._last_mode = 1
            if live_preview_image is not None:
                Flux2StudioPreviewPolishSwitch._cached_image = live_preview_image
                LOGGER.info("[FLUX.2 Preview Switch] Stage 1 cached in RAM; downstream detailers/save blocked.")
                return (ExecutionBlocker(None), live_preview_image, ExecutionBlocker(None))
            if Flux2StudioPreviewPolishSwitch._cached_image is not None:
                return (ExecutionBlocker(None), Flux2StudioPreviewPolishSwitch._cached_image, ExecutionBlocker(None))
            raise ValueError("[FLUX.2 Preview Switch] No Stage 1 preview image received.")

        if m.startswith("2"):
            Flux2StudioPreviewPolishSwitch._last_mode = 2
            if Flux2StudioPreviewPolishSwitch._cached_image is not None:
                LOGGER.info("[FLUX.2 Preview Switch] Instant Save: 0s skipping Stage 1 and detailers.")
                img = Flux2StudioPreviewPolishSwitch._cached_image
                return (ExecutionBlocker(None), img, img)
            if live_preview_image is not None:
                Flux2StudioPreviewPolishSwitch._cached_image = live_preview_image
                return (ExecutionBlocker(None), live_preview_image, live_preview_image)
            raise ValueError("[FLUX.2 Preview Switch] Run mode '1: [Fast Preview] Draft Roll' at least once first.")

        if m.startswith("4"):
            Flux2StudioPreviewPolishSwitch._last_mode = 4
            if external_file_image is not None:
                LOGGER.info("[FLUX.2 Preview Switch] External Image: 0s skipping Stage 1; routing to detailers.")
                return (external_file_image, external_file_image, external_file_image)
            raise ValueError("[FLUX.2 Preview Switch] Select an image in the External LoadImage node first.")

        Flux2StudioPreviewPolishSwitch._last_mode = 3
        if Flux2StudioPreviewPolishSwitch._cached_image is not None:
            LOGGER.info("[FLUX.2 Preview Switch] Polish & Save: 0s skipping Stage 1; routing cached preview to detailers.")
            img = Flux2StudioPreviewPolishSwitch._cached_image
            return (img, img, img)
        if live_preview_image is not None:
            Flux2StudioPreviewPolishSwitch._cached_image = live_preview_image
            return (live_preview_image, live_preview_image, live_preview_image)
        raise ValueError("[FLUX.2 Preview Switch] Run mode '1: [Fast Preview] Draft Roll' at least once first.")


class Flux2StudioFinalSaveGate:
    """Routes final output to SaveImage and A/B Comparer depending on active Preview & Polish mode."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "direct_image": ("IMAGE",),
            },
            "optional": {
                "refined_image": ("IMAGE", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("final_image",)
    FUNCTION = "route"
    CATEGORY = "FLUX.2 Pro Studio"

    @classmethod
    def IS_CHANGED(cls, direct_image, refined_image=None):
        return float("NaN")

    def check_lazy_status(self, direct_image, refined_image=None):
        if Flux2StudioPreviewPolishSwitch._last_mode in (1, 2):
            return []
        return ["refined_image"] if refined_image is None else []

    def route(self, direct_image, refined_image=None):
        if Flux2StudioPreviewPolishSwitch._last_mode == 1:
            return (ExecutionBlocker(None),)
        if Flux2StudioPreviewPolishSwitch._last_mode == 2:
            return (direct_image,)
        if refined_image is not None and not isinstance(refined_image, ExecutionBlocker):
            return (refined_image,)
        return (direct_image,)


class Flux2StudioDetailDaemonPatcher:
    """FLUX.2 Flow-Matching Detail Daemon sigma curve adjuster for skin, fabric, and depth detail."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MODEL",),
                "enabled": ("BOOLEAN", {"default": True}),
                "detail_amount": ("FLOAT", {"default": 0.12, "min": -1.0, "max": 1.5, "step": 0.01}),
                "start": ("FLOAT", {"default": 0.20, "min": 0.0, "max": 1.0, "step": 0.01}),
                "end": ("FLOAT", {"default": 0.80, "min": 0.0, "max": 1.0, "step": 0.01}),
            }
        }

    RETURN_TYPES = ("MODEL",)
    RETURN_NAMES = ("model",)
    FUNCTION = "patch"
    CATEGORY = "FLUX.2 Pro Studio"

    def patch(self, model, enabled=True, detail_amount=0.12, start=0.20, end=0.80):
        if not enabled or abs(detail_amount) < 1e-4:
            return (model,)
        m = model.clone()
        s_val = float(min(start, end))
        e_val = float(max(start, end))
        amt = float(detail_amount)

        sigma_max = None
        sigma_min = None
        try:
            ms = m.get_model_object("model_sampling")
            if ms is not None:
                s_hi = getattr(ms, "sigma_max", None)
                s_lo = getattr(ms, "sigma_min", None)
                if s_hi is not None and s_lo is not None:
                    sigma_max = float(s_hi)
                    sigma_min = float(s_lo)
        except Exception:
            sigma_max = None
            sigma_min = None

        use_log_sigma = (
            sigma_max is not None
            and sigma_min is not None
            and sigma_max > 1.5
            and sigma_max > sigma_min > 0.0
        )
        if use_log_sigma:
            log_max = math.log(sigma_max)
            log_span = max(1e-6, log_max - math.log(sigma_min))

        def detail_daemon_unet_wrapper(apply_model, args):
            inp = args["input"]
            ts = args["timestep"]
            c = args["c"]
            try:
                sigma_val = float(ts.max().detach().cpu())
                progress = None
                if 0.0 < sigma_val <= 1.0 and not use_log_sigma:
                    progress = 1.0 - sigma_val
                elif use_log_sigma and sigma_val > 0.0:
                    progress = (log_max - math.log(max(sigma_val, 1e-6))) / log_span
                    progress = min(1.0, max(0.0, progress))
                elif 0.0 < sigma_val <= 1.0:
                    progress = 1.0 - sigma_val

                if progress is not None and s_val <= progress <= e_val and (e_val - s_val) > 1e-4:
                    mid = s_val + 0.5 * (e_val - s_val)
                    if progress <= mid:
                        t = (progress - s_val) / max(1e-6, (mid - s_val))
                        curve = 0.5 * (1.0 - math.cos(t * math.pi))
                    else:
                        t = (progress - mid) / max(1e-6, (e_val - mid))
                        curve = 0.5 * (1.0 + math.cos(t * math.pi))
                    dd_adj = curve * amt * 0.1
                    ts = ts * max(1e-5, 1.0 - dd_adj)
            except Exception:
                pass
            return apply_model(inp, ts, **c)

        m.set_model_unet_function_wrapper(detail_daemon_unet_wrapper)
        return (m,)


class Flux2StudioQualityMaster:
    """Post-refiner finisher: optional scaling, pre-refiner soft blend, fabric sharpen, sensor grain."""

    SCALE_MAP = {
        "1.0x (Keep Current Resolution - Recommended)": 1.0,
        "1.25x (Upscale 1.25x)": 1.25,
        "1.5x (Upscale 1.5x)": 1.5,
        "2.0x (Upscale 2.0x)": 2.0,
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "target_scale": (
                    list(cls.SCALE_MAP.keys()) + ["Custom (use custom_scale)"],
                    {"default": "1.0x (Keep Current Resolution - Recommended)"},
                ),
                "custom_scale": ("FLOAT", {"default": 1.0, "min": 0.25, "max": 4.0, "step": 0.05}),
                "soft_blend": ("FLOAT", {"default": 0.25, "min": 0.0, "max": 1.0, "step": 0.05}),
                "fabric_detail": ("FLOAT", {"default": 0.00, "min": 0.0, "max": 1.0, "step": 0.02}),
                "sensor_grain": ("FLOAT", {"default": 0.012, "min": 0.0, "max": 0.15, "step": 0.005}),
            },
            "optional": {
                "base_image_opt": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "INT", "INT")
    RETURN_NAMES = ("image", "final_width", "final_height")
    FUNCTION = "process"
    CATEGORY = "FLUX.2 Pro Studio"

    def process(
        self,
        image,
        target_scale,
        custom_scale=1.0,
        soft_blend=0.25,
        fabric_detail=0.00,
        sensor_grain=0.012,
        base_image_opt=None,
    ):
        import torch
        import torch.nn.functional as F

        if "Custom" in str(target_scale) or target_scale not in self.SCALE_MAP:
            scale = float(custom_scale)
        else:
            scale = self.SCALE_MAP[target_scale]

        _, h, w, _ = image.shape
        target_h = (max(64, int(round(h * scale))) // 8) * 8
        target_w = (max(64, int(round(w * scale))) // 8) * 8

        out = image
        if target_h != h or target_w != w:
            permuted = image.permute(0, 3, 1, 2)
            resized = F.interpolate(permuted, size=(target_h, target_w), mode="bicubic", align_corners=False)
            out = resized.permute(0, 2, 3, 1).clamp(0.0, 1.0)

        if base_image_opt is not None and soft_blend > 0.001:
            b_perm = base_image_opt.permute(0, 3, 1, 2)
            if base_image_opt.shape[1] != target_h or base_image_opt.shape[2] != target_w:
                b_resized = F.interpolate(b_perm, size=(target_h, target_w), mode="bicubic", align_corners=False)
            else:
                b_resized = b_perm
            b_img = b_resized.permute(0, 2, 3, 1).to(out.device, dtype=out.dtype).clamp(0.0, 1.0)
            alpha = float(min(1.0, max(0.0, soft_blend)))
            out = ((1.0 - alpha) * out + alpha * b_img).clamp(0.0, 1.0)

        if fabric_detail > 0.001:
            p_out = out.permute(0, 3, 1, 2)
            blur = F.avg_pool2d(p_out, kernel_size=3, stride=1, padding=1)
            detail = p_out - blur
            p_out = p_out + detail * (fabric_detail * 0.8)
            out = p_out.permute(0, 2, 3, 1).clamp(0.0, 1.0)

        if sensor_grain > 0.001:
            noise = torch.randn_like(out) * sensor_grain
            lum = 0.299 * out[:, :, :, 0:1] + 0.587 * out[:, :, :, 1:2] + 0.114 * out[:, :, :, 2:3]
            weight = (1.0 - torch.abs(lum - 0.5) * 1.5).clamp(0.2, 1.0)
            out = (out + noise * weight).clamp(0.0, 1.0)

        return (out, target_w, target_h)


class Flux2StudioVRAMCleanup:
    """Lightweight built-in pass-through VRAM cleanup between Stage 1, Detailers, and Refiner."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "cleanup"
    CATEGORY = "FLUX.2 Pro Studio"

    def cleanup(self, image):
        gc.collect()
        try:
            import comfy.model_management as mm

            mm.soft_empty_cache()
        except Exception:
            pass
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
        return (image,)


class Flux2StudioSeedVariance:
    """Injects deterministic variance into conditioning token embeddings to break Turbo same-face/pose collapse."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "conditioning": ("CONDITIONING",),
                "enabled": ("BOOLEAN", {"default": True}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                "strength": ("FLOAT", {"default": 0.35, "min": 0.0, "max": 1.0, "step": 0.01}),
                "randomize_percent": ("FLOAT", {"default": 75.0, "min": 5.0, "max": 100.0, "step": 5.0}),
            },
            "optional": {
                "apply_to_pooled": ("BOOLEAN", {"default": False}),
            },
        }

    RETURN_TYPES = ("CONDITIONING",)
    RETURN_NAMES = ("conditioning",)
    FUNCTION = "apply"
    CATEGORY = "FLUX.2 Pro Studio"

    @staticmethod
    def _perturb_tensor(tensor, gen, strength: float, pct: float):
        import torch

        if tensor is None or not torch.is_tensor(tensor) or tensor.numel() == 0:
            return tensor
        orig_dtype = tensor.dtype
        orig_device = tensor.device
        t_f = tensor.detach().to(device="cpu", dtype=torch.float32)
        std = t_f.std(dim=-1, keepdim=True).clamp_min(1e-6)
        noise = torch.randn(t_f.shape, generator=gen, dtype=torch.float32) * std * float(strength)
        if pct < 99.9:
            mask = (torch.rand(t_f.shape, generator=gen, dtype=torch.float32) < (pct / 100.0)).to(torch.float32)
            noise = noise * mask
        orig_norm = t_f.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        perturbed = t_f + noise
        new_norm = perturbed.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        # Preserve token embedding norm so prompt meaning stays intact while diversifying layout/identity
        perturbed = perturbed * (orig_norm / new_norm)
        return perturbed.to(device=orig_device, dtype=orig_dtype)

    def apply(self, conditioning, enabled=True, seed=0, strength=0.35, randomize_percent=75.0, apply_to_pooled=False):
        if not enabled or abs(float(strength)) < 1e-4 or float(randomize_percent) <= 0.0:
            return (conditioning,)

        import torch

        gen = torch.Generator(device="cpu")
        gen.manual_seed(int(seed) & 0xFFFFFFFFFFFFFFFF)
        pct = max(0.0, min(100.0, float(randomize_percent)))
        s_val = float(strength)

        out_cond = []
        for entry in conditioning:
            t = entry[0]
            meta = dict(entry[1]) if len(entry) > 1 and isinstance(entry[1], dict) else {}
            t_new = self._perturb_tensor(t, gen, s_val, pct)
            if apply_to_pooled and "pooled_output" in meta and meta["pooled_output"] is not None:
                meta["pooled_output"] = self._perturb_tensor(meta["pooled_output"], gen, s_val * 0.5, pct)
            out_cond.append([t_new, meta])
        return (out_cond,)


class Flux2StudioOptionalRoute:
    """Pass-through router that returns override_image when active, or falls back to base_image when bypassed."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "base_image": ("IMAGE",),
            },
            "optional": {
                "override_image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "route"
    CATEGORY = "FLUX.2 Pro Studio"

    def route(self, base_image, override_image=None):
        if override_image is not None and not isinstance(override_image, ExecutionBlocker):
            return (override_image,)
        return (base_image,)


class Flux2StudioEngineCockpit:
    """Lazy 3-choice v2.0 cockpit controller:
    - Model: 9B (default, Non-Commercial) / 4B (fast, Apache-2.0)
    - Generation Mode: Realistic, 10 steps (default) / Fast, 4 steps
    - Face Refine: OFF (default) / ON (linked to Zone 4-1 via UI + auto CFG)

    Only the selected model/text-encoder pair is loaded (lazy evaluation).
    Includes an encoder dimension mismatch guard (Qwen3-8B vs Qwen3-4B) and
    optional advanced override widgets for custom steps and CFG.
    """

    MODEL_TIERS = [
        "9B (Realistic Default - Non-Commercial)",
        "4B (Fast - Apache-2.0 Commercial)",
    ]
    GEN_MODES = [
        "Realistic, 10 steps",
        "Fast, 4 steps",
    ]
    FACE_REFINE_MODES = [
        "OFF (Default)",
        "ON (Zone 4-1 Face Detailer)",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model_tier": (cls.MODEL_TIERS, {"default": cls.MODEL_TIERS[0]}),
                "generation_mode": (cls.GEN_MODES, {"default": cls.GEN_MODES[0]}),
                "face_refine": (cls.FACE_REFINE_MODES, {"default": cls.FACE_REFINE_MODES[0]}),
                "use_custom_sampler": ("BOOLEAN", {"default": False}),
                "custom_steps": ("INT", {"default": 10, "min": 1, "max": 50, "step": 1}),
                "custom_cfg": ("FLOAT", {"default": 1.8, "min": 1.0, "max": 10.0, "step": 0.1}),
            },
            "optional": {
                "model_9b": ("MODEL", {"lazy": True}),
                "clip_9b": ("CLIP", {"lazy": True}),
                "model_4b": ("MODEL", {"lazy": True}),
                "clip_4b": ("CLIP", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("MODEL", "CLIP", "INT", "FLOAT", "FLOAT")
    RETURN_NAMES = ("model", "clip", "steps", "cfg", "face_detailer_cfg")
    FUNCTION = "select"
    CATEGORY = "FLUX.2 Pro Studio"

    def check_lazy_status(
        self,
        model_tier,
        generation_mode,
        face_refine,
        use_custom_sampler=False,
        custom_steps=10,
        custom_cfg=1.8,
        model_9b=None,
        clip_9b=None,
        model_4b=None,
        clip_4b=None,
    ):
        needed = []
        if str(model_tier).startswith("9B"):
            if model_9b is None:
                needed.append("model_9b")
            if clip_9b is None:
                needed.append("clip_9b")
        else:
            if model_4b is None:
                needed.append("model_4b")
            if clip_4b is None:
                needed.append("clip_4b")
        return needed

    @staticmethod
    def _detect_model_context_dim(model) -> int | None:
        try:
            dm = getattr(getattr(model, "model", None), "diffusion_model", None)
            if dm is None:
                return None
            params = getattr(dm, "params", None)
            ctx_dim = getattr(params, "context_in_dim", None)
            if isinstance(ctx_dim, int) and ctx_dim > 0:
                return ctx_dim
            txt_in = getattr(dm, "txt_in", None)
            in_feat = getattr(txt_in, "in_features", None)
            if isinstance(in_feat, int) and in_feat > 0:
                return in_feat
        except Exception:
            pass
        return None

    @staticmethod
    def _detect_clip_hidden_dim(clip) -> int | None:
        try:
            csm = getattr(clip, "cond_stage_model", None)
            if csm is None:
                return None
            for attr in ("hidden_size", "dim"):
                val = getattr(csm, attr, None)
                if isinstance(val, int) and val > 0:
                    return val
            for module in csm.modules():
                cfg = getattr(module, "config", None)
                hs = getattr(cfg, "hidden_size", None) if cfg is not None else None
                if isinstance(hs, int) and hs > 0:
                    return hs
                emb = getattr(module, "embed_tokens", None)
                w = getattr(emb, "weight", None) if emb is not None else None
                if w is not None and hasattr(w, "shape") and len(w.shape) == 2:
                    dim = int(w.shape[-1])
                    if dim in (2560, 4096):
                        return dim
        except Exception:
            pass
        return None

    @classmethod
    def _guard_encoder_match(cls, model, clip) -> None:
        ctx_dim = cls._detect_model_context_dim(model)
        clip_dim = cls._detect_clip_hidden_dim(clip)
        if ctx_dim is None or clip_dim is None:
            return
        if ctx_dim == 12288 and clip_dim == 2560:
            raise ValueError(
                "[FLUX.2 Studio] Encoder mismatch: 9B model requires Qwen3-8B text encoder "
                "(got Qwen3-4B). Select Qwen3-8B in [1-4] or switch Model to 4B."
            )
        if ctx_dim == 7680 and clip_dim == 4096:
            raise ValueError(
                "[FLUX.2 Studio] Encoder mismatch: 4B model requires Qwen3-4B text encoder "
                "(got Qwen3-8B). Select Qwen3-4B in [1-4b] or switch Model to 9B."
            )

    def select(
        self,
        model_tier,
        generation_mode,
        face_refine,
        use_custom_sampler=False,
        custom_steps=10,
        custom_cfg=1.8,
        model_9b=None,
        clip_9b=None,
        model_4b=None,
        clip_4b=None,
    ):
        is_9b = str(model_tier).startswith("9B")
        if is_9b:
            if model_9b is None or clip_9b is None:
                raise ValueError(
                    "[FLUX.2 Studio] 9B model or Qwen3-8B text encoder is missing. "
                    "Connect [1-1] and [1-4], or switch Model to 4B."
                )
            model, clip = model_9b, clip_9b
        else:
            if model_4b is None or clip_4b is None:
                raise ValueError(
                    "[FLUX.2 Studio] 4B model or Qwen3-4B text encoder is missing. "
                    "Connect [1-1b] and [1-4b], or switch Model to 9B."
                )
            model, clip = model_4b, clip_4b

        self._guard_encoder_match(model, clip)

        if bool(use_custom_sampler):
            steps = max(1, int(custom_steps))
            cfg = float(custom_cfg)
            fd_cfg = 1.0 if steps <= 5 else 1.6
        elif str(generation_mode).startswith("Fast"):
            steps = 4
            cfg = 1.0
            fd_cfg = 1.0
        else:
            steps = 10
            cfg = 1.8
            fd_cfg = 1.6

        return (model, clip, steps, cfg, fd_cfg)
