"""FLUX.2 Klein Pro Studio v2.0 interactive modules (MIT License).

Provides:
  - Flux2StudioDepthMannequin3D: Analytic 3D humanoid depth map renderer (zero external deps, MIT)
  - Flux2Studio3DStage: Interactive 3D Virtual Camera Stage + Lighting Sphere with
    camera-only / light-only prompt separation, 0-degree safe handling, backlight support,
    Stage-1-only prompt isolation, and optional 9B-only Depth Pose Lock (mutual-excluded with R-1..R-3)
  - Flux2StudioOutpaintPrep: Mode 4 canvas expansion using unified green-fill ReferenceLatent
    (9B works natively with zero extra LoRA; 4B uses optional Apache-2.0 fal outpaint LoRA)
  - Flux2StudioOutpaintComposite: Restores 100% original pixels with feathered outer seam blend
    (strict pass-through in Modes 1-3, MAE 0.0)
"""

from __future__ import annotations

import json
import logging
import math
import os
from collections import OrderedDict

import node_helpers
import numpy as np
import torch

LOGGER = logging.getLogger("Flux2ProStudio.v2")

NO_LORA = "None"
_LORA_CACHE: "OrderedDict[tuple, dict]" = OrderedDict()
_LORA_CACHE_MAX = 4

DEPTH_LORA_DEFAULT_NAME = "depth_control_klein9b_01.safetensors"
DEPTH_LORA_GUIDE = (
    f"Optional 9B Depth Pose Lock LoRA not found. Download '{DEPTH_LORA_DEFAULT_NAME}' "
    "from https://civitai.com/models/2693012 and place it in ComfyUI/models/loras/."
)
OUTPAINT_4B_LORA_NAME = "LyNiaZ53Tudg0J6sT8Xbx_pytorch_lora_weights_comfy_converted.safetensors"
OUTPAINT_4B_GUIDE = (
    f"Optional 4B Outpaint LoRA (Apache-2.0) not found. Download '{OUTPAINT_4B_LORA_NAME}' "
    "from https://huggingface.co/fal/flux-2-klein-4B-outpaint-lora and place it in ComfyUI/models/loras/."
)

MAX_OUTPAINT_PIXELS = 1_500_000


def _get_lora_list() -> list[str]:
    try:
        import folder_paths

        return [NO_LORA] + list(folder_paths.get_filename_list("loras"))
    except Exception:
        return [NO_LORA]


def _find_lora_match(loras: list[str], *needles: str) -> str:
    for nd in needles:
        low = nd.lower()
        for name in loras:
            if low in name.lower():
                return name
    return NO_LORA


def _load_lora_cached(name: str) -> dict:
    import comfy.utils
    import folder_paths

    path = folder_paths.get_full_path_or_raise("loras", name)
    try:
        st = os.stat(path)
        key = (path, st.st_mtime_ns, st.st_size)
    except OSError:
        key = (path, 0, 0)
    sd = _LORA_CACHE.get(key)
    if sd is None:
        for stale in [k for k in _LORA_CACHE if k[0] == path]:
            del _LORA_CACHE[stale]
        sd = comfy.utils.load_torch_file(path, safe_load=True)
        _LORA_CACHE[key] = sd
        while len(_LORA_CACHE) > _LORA_CACHE_MAX:
            _LORA_CACHE.popitem(last=False)
    else:
        _LORA_CACHE.move_to_end(key)
    return sd


def _apply_lora_model_only(model, lora_name: str, strength: float = 1.0):
    import comfy.sd

    if not lora_name or lora_name == NO_LORA or abs(float(strength)) < 1e-4:
        return model
    sd = _load_lora_cached(lora_name)
    patched, _ = comfy.sd.load_lora_for_models(model, None, sd, float(strength), 0.0)
    return patched


def _append_reference_latent(conditioning, latent_dict):
    return node_helpers.conditioning_set_values(
        conditioning, {"reference_latents": [latent_dict["samples"]]}, append=True
    )


def _num_or(val, fallback: float) -> float:
    if val is None or val == "":
        return float(fallback)
    try:
        f = float(val)
        return fallback if math.isnan(f) else f
    except Exception:
        return float(fallback)


def _detect_is_4b_model(model) -> bool | None:
    try:
        dm = getattr(getattr(model, "model", None), "diffusion_model", None)
        if dm is None:
            return None
        params = getattr(dm, "params", None)
        ctx_dim = getattr(params, "context_in_dim", None)
        if not isinstance(ctx_dim, int):
            txt_in = getattr(dm, "txt_in", None)
            ctx_dim = getattr(txt_in, "in_features", None)
        if ctx_dim == 7680:
            return True
        if ctx_dim == 12288:
            return False
    except Exception:
        pass
    return None


class Flux2StudioDepthMannequin3D:
    """Analytic 3D humanoid depth map renderer (MIT, zero external 3D deps)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "azimuth_deg": ("FLOAT", {"default": 0.0, "min": -180.0, "max": 180.0, "step": 1.0}),
                "elevation_deg": ("FLOAT", {"default": 0.0, "min": -45.0, "max": 60.0, "step": 1.0}),
                "distance": ("FLOAT", {"default": 2.9, "min": 1.2, "max": 6.0, "step": 0.05}),
                "width": ("INT", {"default": 896, "min": 256, "max": 4096, "step": 16}),
                "height": ("INT", {"default": 1152, "min": 256, "max": 4096, "step": 16}),
                "fov_deg": ("FLOAT", {"default": 42.0, "min": 20.0, "max": 90.0, "step": 1.0}),
                "include_floor": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("depth_image",)
    FUNCTION = "render"
    CATEGORY = "FLUX.2 Pro Studio"

    @staticmethod
    def _sample_segment_pts(p0, p1, r0, r1, n_len=24, n_rad=16):
        p0 = np.asarray(p0, dtype=np.float32)
        p1 = np.asarray(p1, dtype=np.float32)
        axis = p1 - p0
        length = float(np.linalg.norm(axis))
        if length < 1e-5:
            return np.zeros((0, 3), dtype=np.float32)
        u = axis / length
        ref = np.array([0.0, 0.0, 1.0], dtype=np.float32) if abs(u[2]) < 0.9 else np.array([1.0, 0.0, 0.0], dtype=np.float32)
        v = np.cross(u, ref)
        v /= np.linalg.norm(v)
        w = np.cross(u, v)

        ts = np.linspace(0.0, 1.0, n_len, dtype=np.float32)
        ang = np.linspace(0.0, 2.0 * math.pi, n_rad, endpoint=False, dtype=np.float32)
        ca, sa = np.cos(ang), np.sin(ang)

        pts = []
        for t in ts:
            c = p0 + t * axis
            r = r0 * (1.0 - t) + r1 * t
            ring = c[None, :] + r * (ca[:, None] * v[None, :] + sa[:, None] * w[None, :])
            pts.append(ring)
        return np.concatenate(pts, axis=0)

    @staticmethod
    def _sample_ellipsoid(center, radii, n_lat=18, n_lon=28):
        c = np.asarray(center, dtype=np.float32)
        rx, ry, rz = radii
        th = np.linspace(0.0, math.pi, n_lat, dtype=np.float32)
        ph = np.linspace(0.0, 2.0 * math.pi, n_lon, endpoint=False, dtype=np.float32)
        TH, PH = np.meshgrid(th, ph, indexing="ij")
        x = c[0] + rx * np.sin(TH) * np.cos(PH)
        y = c[1] + ry * np.cos(TH)
        z = c[2] + rz * np.sin(TH) * np.sin(PH)
        return np.stack([x, y, z], axis=-1).reshape(-1, 3)

    def render(self, azimuth_deg=0.0, elevation_deg=0.0, distance=2.9, width=896, height=1152, fov_deg=42.0, include_floor=True):
        import cv2

        W, H = int(width), int(height)
        rw, rh = min(W, 448), int(round(min(W, 448) * H / max(1, W)))

        clouds = [
            self._sample_ellipsoid((0.0, 1.56, 0.01), (0.095, 0.120, 0.106), 34, 48),
            self._sample_segment_pts((0.0, 1.37, 0.0), (0.0, 1.49, 0.01), 0.058, 0.052, 20, 28),
            self._sample_ellipsoid((0.0, 1.53, -0.055), (0.108, 0.148, 0.098), 28, 38),
            self._sample_ellipsoid((0.0, 1.55, 0.112), (0.018, 0.028, 0.026), 14, 18),
            self._sample_ellipsoid((0.0, 1.24, 0.01), (0.190, 0.160, 0.108), 36, 52),
            self._sample_ellipsoid((0.0, 1.07, 0.005), (0.135, 0.138, 0.092), 28, 42),
            self._sample_ellipsoid((0.0, 0.92, -0.01), (0.170, 0.128, 0.108), 32, 46),
            self._sample_segment_pts((-0.19, 1.33, 0.0), (-0.23, 1.04, 0.01), 0.054, 0.045, 34, 28),
            self._sample_segment_pts((-0.23, 1.04, 0.01), (-0.24, 0.78, 0.04), 0.044, 0.034, 30, 24),
            self._sample_segment_pts((0.19, 1.33, 0.0), (0.23, 1.04, 0.01), 0.054, 0.045, 34, 28),
            self._sample_segment_pts((0.23, 1.04, 0.01), (0.24, 0.78, 0.04), 0.044, 0.034, 30, 24),
            self._sample_segment_pts((-0.095, 0.89, 0.0), (-0.090, 0.47, 0.01), 0.085, 0.060, 42, 32),
            self._sample_segment_pts((-0.090, 0.47, 0.01), (-0.090, 0.07, -0.01), 0.058, 0.040, 40, 28),
            self._sample_segment_pts((0.095, 0.89, 0.0), (0.090, 0.47, 0.01), 0.085, 0.060, 42, 32),
            self._sample_segment_pts((0.090, 0.47, 0.01), (0.090, 0.07, -0.01), 0.058, 0.040, 40, 28),
            self._sample_segment_pts((-0.090, 0.04, -0.03), (-0.095, 0.035, 0.14), 0.044, 0.036, 20, 22),
            self._sample_segment_pts((0.090, 0.04, -0.03), (0.095, 0.035, 0.14), 0.044, 0.036, 20, 22),
        ]
        pts = np.concatenate(clouds, axis=0)

        target = np.array([0.0, 0.96 if distance >= 2.2 else 1.28, 0.0], dtype=np.float32)
        az = math.radians(float(azimuth_deg))
        el = math.radians(float(elevation_deg))
        d = float(distance)
        cam_pos = target + np.array([
            d * math.cos(el) * math.sin(az),
            d * math.sin(el),
            d * math.cos(el) * math.cos(az),
        ], dtype=np.float32)
        cam_pos[1] = max(0.14, float(cam_pos[1]))

        fwd = target - cam_pos
        fwd /= np.linalg.norm(fwd)
        world_up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        right = np.cross(fwd, world_up)
        if np.linalg.norm(right) < 1e-4:
            right = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)

        rel = pts - cam_pos[None, :]
        cx = rel @ right
        cy = rel @ up
        cz = rel @ fwd
        valid = cz > 0.25
        cx, cy, cz = cx[valid], cy[valid], cz[valid]

        fy = (rh * 0.5) / math.tan(math.radians(float(fov_deg) * 0.5))
        u = np.round(cx * fy / cz + rw * 0.5).astype(np.int32)
        v = np.round(-cy * fy / cz + rh * 0.5).astype(np.int32)
        inb = (u >= 0) & (u < rw) & (v >= 0) & (v < rh)
        u, v, cz = u[inb], v[inb], cz[inb]

        zbuf = np.full((rh, rw), 1e6, dtype=np.float32)
        if include_floor:
            yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
            dx_cam = (xx - rw * 0.5) / fy
            dy_cam = -(yy - rh * 0.5) / fy
            dir_y = dx_cam * right[1] + dy_cam * up[1] + fwd[1]
            denom = np.where(dir_y < -1e-4, dir_y, -1e-4)
            t_hit = -cam_pos[1] / denom
            dir_x = dx_cam * right[0] + dy_cam * up[0] + fwd[0]
            dir_z = dx_cam * right[2] + dy_cam * up[2] + fwd[2]
            hx = cam_pos[0] + t_hit * dir_x
            hz = cam_pos[2] + t_hit * dir_z
            floor_ok = (dir_y < -1e-4) & (t_hit > 0.25) & (t_hit < 18.0) & (np.abs(hx) < 8.0) & (np.abs(hz) < 8.0)
            zbuf[floor_ok] = t_hit[floor_ok]

        order = np.argsort(-cz)
        u, v, cz = u[order], v[order], cz[order]
        body_z = np.full((rh, rw), 1e6, dtype=np.float32)
        for dy in range(-3, 4):
            vv = np.clip(v + dy, 0, rh - 1)
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 11:
                    uu = np.clip(u + dx, 0, rw - 1)
                    body_z[vv, uu] = np.minimum(body_z[vv, uu], cz)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        body_hit = (body_z < 1e5).astype(np.uint8)
        closed_hit = cv2.morphologyEx(body_hit, cv2.MORPH_CLOSE, kernel)
        z_dil = cv2.erode(np.where(body_z < 1e5, body_z, 1e6).astype(np.float32), kernel)
        fill_mask = (closed_hit > 0) & (body_z >= 1e5) & (z_dil < 1e5)
        body_z[fill_mask] = z_dil[fill_mask]

        zbuf = np.minimum(zbuf, body_z)
        has_hit = zbuf < 1e5
        depth = np.zeros((rh, rw), dtype=np.float32)
        if has_hit.any():
            near = max(0.3, d - 1.2)
            far = d + 3.2
            depth[has_hit] = 1.0 - np.clip((zbuf[has_hit] - near) / (far - near), 0.0, 1.0)

        depth = cv2.GaussianBlur(depth, (7, 7), 0)
        depth_up = cv2.resize(depth, (W, H), interpolation=cv2.INTER_LINEAR)
        rgb = np.stack([depth_up, depth_up, depth_up], axis=-1)
        return (torch.from_numpy(rgb.astype(np.float32)).unsqueeze(0),)


class Flux2Studio3DStage:
    """Interactive 3D Virtual Camera Stage + Lighting Sphere for FLUX.2 Klein Pro Studio v2.0.

    - Default OFF: returns (base_positive, model, "", "3D Stage: OFF") with ZERO re-encoding (MAE 0).
    - Separate camera-only & light-only cues (moving only light never adds framing text).
    - Appends English cues AFTER user prompt (protects leading LoRA trigger words).
    - Stage 1 only (never alters clean_positive feeding Detailers 4-1..4-5).
    - Optional 9B-only Pose Lock (Depth Control LoKR, mutually excluded with R-1..R-3).
    """

    LENS_FOCALS = [
        "Auto",
        "24mm wide-angle lens",
        "35mm natural lens",
        "50mm portrait lens",
        "85mm telephoto shallow DOF",
        "135mm telephoto compression",
    ]
    LIGHT_MOODS = [
        "Auto",
        "Soft natural window daylight",
        "Golden hour warm sunlight",
        "Clean bright studio softbox",
        "Moody directional rim light",
        "Cool blue hour dusk light",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        loras = _get_lora_list()
        return {
            "required": {
                "base_prompt": ("STRING", {"forceInput": True}),
                "base_positive": ("CONDITIONING", {"forceInput": True}),
                "model": ("MODEL",),
                "clip": ("CLIP",),
                "vae": ("VAE",),
                "enabled": ("BOOLEAN", {"default": False}),
                "depth_lock": ("BOOLEAN", {"default": False}),
                "depth_strength": ("FLOAT", {"default": 1.0, "min": 0.3, "max": 1.3, "step": 0.05}),
                "cam_azimuth": ("FLOAT", {"default": 0.0, "min": -180.0, "max": 180.0, "step": 1.0}),
                "cam_elevation": ("FLOAT", {"default": 0.0, "min": -45.0, "max": 60.0, "step": 1.0}),
                "cam_distance": ("FLOAT", {"default": 2.9, "min": 1.2, "max": 6.0, "step": 0.05}),
                "lens_focal": (cls.LENS_FOCALS, {"default": "Auto"}),
                "light_azimuth": ("FLOAT", {"default": 35.0, "min": -180.0, "max": 180.0, "step": 1.0}),
                "light_elevation": ("FLOAT", {"default": 35.0, "min": -30.0, "max": 85.0, "step": 1.0}),
                "light_mood": (cls.LIGHT_MOODS, {"default": "Auto"}),
                "stage_json": ("STRING", {"default": "", "multiline": False}),
                "depth_lora_name": (loras, {"default": _find_lora_match(loras, "depth_control_klein9b")}),
            },
            "optional": {
                "width": ("INT", {"default": 896, "min": 256, "max": 4096, "step": 16}),
                "height": ("INT", {"default": 1152, "min": 256, "max": 4096, "step": 16}),
            },
        }

    RETURN_TYPES = ("CONDITIONING", "MODEL", "STRING", "STRING")
    RETURN_NAMES = ("stage1_positive", "stage1_model", "compiled_cue", "summary")
    FUNCTION = "apply_stage"
    CATEGORY = "FLUX.2 Pro Studio"

    @staticmethod
    def _compile_camera_cue(az: float, el: float, dist: float, gaze: str = "auto") -> list[str]:
        parts = []
        a = ((float(az) + 180.0) % 360.0) - 180.0
        aa = abs(a)
        side = "left" if a < -15 else ("right" if a > 15 else "")
        if aa >= 145:
            if str(gaze or "auto").strip().lower() in ("camera", "away"):
                parts.append("seen directly from behind")
            else:
                parts.append("seen from behind, rear over-the-shoulder view")
        elif aa >= 105:
            parts.append(f"rear three-quarter view from the {side}")
        elif aa >= 65:
            parts.append(f"side profile view from the {side}")
        elif aa >= 20:
            parts.append(f"front three-quarter view from the {side}")

        if el <= -18:
            parts.append("dramatic low angle looking steeply upward")
        elif el <= -7:
            parts.append("low angle looking upward")
        elif el >= 26:
            parts.append("high angle looking down")
        elif el >= 12:
            parts.append("slightly elevated angle")

        if dist < 1.55:
            parts.append("close-up portrait framing")
        elif dist < 2.15:
            parts.append("medium close-up framing")
        elif dist < 2.75:
            parts.append("waist-up medium shot")
        elif dist < 3.45:
            parts.append("full-body shot")
        else:
            parts.append("wide establishing shot")
        return parts

    @staticmethod
    def _compile_gaze_cue(gaze: str, cam_az: float) -> str:
        g = str(gaze or "auto").strip().lower()
        if g not in ("camera", "away"):
            return ""
        aa = abs(((float(cam_az) + 180.0) % 360.0) - 180.0)
        if aa >= 145.0:
            if g == "camera":
                return "looking back over the shoulder at the camera"
            return "back of the head toward the camera, face not visible, looking into the distance"
        if aa >= 105.0:
            if g == "camera":
                return "looking back over the shoulder at the camera"
            return "head turned away from the camera, looking into the distance"
        if g == "camera":
            return "looking directly at the camera"
        return "looking away from the camera, gaze directed off-frame"

    @staticmethod
    def _compile_light_dir(laz: float, lel: float) -> str:
        a = ((float(laz) + 180.0) % 360.0) - 180.0
        if abs(a) >= 130:
            d = "strong backlight rim"
        elif a < -25:
            d = "key light from the left side"
        elif a > 25:
            d = "key light from the right side"
        else:
            d = "soft frontal key light"
        if lel >= 62:
            d += " from high above"
        elif lel <= 0:
            d += " from a low angle"
        return d

    def apply_stage(
        self,
        base_prompt: str,
        base_positive,
        model,
        clip,
        vae,
        enabled: bool = False,
        depth_lock: bool = False,
        depth_strength: float = 1.0,
        cam_azimuth: float = 0.0,
        cam_elevation: float = 0.0,
        cam_distance: float = 2.9,
        lens_focal: str = "Auto",
        light_azimuth: float = 35.0,
        light_elevation: float = 35.0,
        light_mood: str = "Auto",
        stage_json: str = "",
        depth_lora_name: str = NO_LORA,
        width: int = 896,
        height: int = 1152,
    ):
        if not enabled:
            return (base_positive, model, "", "3D Stage: OFF (prompt unchanged)")

        cam_active = None
        light_active = None
        is_4b_flag = False
        refs_active_flag = False
        gaze = "auto"

        if stage_json and stage_json.strip().startswith("{"):
            try:
                st = json.loads(stage_json)
                cam_azimuth = _num_or(st.get("cam_az"), cam_azimuth)
                cam_elevation = _num_or(st.get("cam_el"), cam_elevation)
                cam_distance = _num_or(st.get("cam_dist"), cam_distance)
                light_azimuth = _num_or(st.get("light_az"), light_azimuth)
                light_elevation = _num_or(st.get("light_el"), light_elevation)
                if "cam_active" in st:
                    cam_active = bool(st["cam_active"])
                if "light_active" in st:
                    light_active = bool(st["light_active"])
                if "is_4b" in st:
                    is_4b_flag = bool(st["is_4b"])
                if "refs_active" in st:
                    refs_active_flag = bool(st["refs_active"])
                g_raw = str(st.get("gaze", "auto")).strip().lower()
                if g_raw in ("auto", "camera", "away"):
                    gaze = g_raw
            except Exception:
                pass

        if cam_active is None:
            cam_active = (
                abs(float(cam_azimuth)) > 0.5
                or abs(float(cam_elevation)) > 0.5
                or abs(float(cam_distance) - 2.9) > 0.03
                or (lens_focal and lens_focal != "Auto")
            )
        if light_active is None:
            light_active = (
                abs(float(light_azimuth) - 35.0) > 0.5
                or abs(float(light_elevation) - 35.0) > 0.5
                or (light_mood and light_mood != "Auto")
            )

        cues: list[str] = []
        if cam_active:
            cues.extend(self._compile_camera_cue(cam_azimuth, cam_elevation, cam_distance, gaze=gaze))
            if lens_focal and lens_focal != "Auto":
                cues.append(lens_focal)
        if gaze in ("camera", "away"):
            g_cue = self._compile_gaze_cue(gaze, cam_azimuth if cam_active else 0.0)
            if g_cue:
                cues.append(g_cue)
        if light_active:
            if light_mood and light_mood != "Auto":
                cues.append(light_mood)
            cues.append(self._compile_light_dir(light_azimuth, light_elevation))

        out_model = model
        depth_note = "prompt-only"
        use_depth = bool(depth_lock)
        if use_depth:
            detected_4b = _detect_is_4b_model(model)
            if is_4b_flag or detected_4b is True:
                raise ValueError("[FLUX.2 3D Stage] Pose Lock (Depth) is 9B-only. Switch Model to 9B or turn Pose Lock OFF.")
            if refs_active_flag:
                raise ValueError("[FLUX.2 3D Stage] Pose Lock cannot run together with R-1..R-3 references (image 1 slot conflict).")
            if not depth_lora_name or depth_lora_name == NO_LORA:
                raise ValueError(f"[FLUX.2 3D Stage] {DEPTH_LORA_GUIDE}")
            cues.append("generate a photo using the depth map in image 1")

        if not cues and not use_depth:
            return (base_positive, model, "", "3D Stage: ON (neutral — no cue added)")

        cue_str = ", ".join(cues)
        base = (base_prompt or "").strip().rstrip(" ,.")
        final_prompt = f"{base}, {cue_str}." if base else f"{cue_str}."

        out_pos = clip.encode_from_tokens_scheduled(clip.tokenize(final_prompt))

        if use_depth:
            depth_img = Flux2StudioDepthMannequin3D().render(
                azimuth_deg=cam_azimuth,
                elevation_deg=cam_elevation,
                distance=cam_distance,
                width=int(width),
                height=int(height),
                fov_deg=42.0,
                include_floor=True,
            )[0]
            depth_lat = {"samples": vae.encode(depth_img[:, :, :, :3])}
            out_pos = _append_reference_latent(out_pos, depth_lat)
            out_model = _apply_lora_model_only(model, depth_lora_name, float(depth_strength))
            depth_note = f"Pose Lock ON (str={float(depth_strength):.2f})"

        summary = f"3D Stage ON | cam={int(cam_active)} light={int(light_active)} gaze={gaze} | {depth_note}"
        return (out_pos, out_model, cue_str, summary)


class Flux2StudioOutpaintPrep:
    """Mode 4 Outpaint canvas expansion using unified green-fill ReferenceLatent.

    - Inactive (Modes 1-3): pure 0ms pass-through (zero errors even without image/LoRA).
    - Active (Mode 4): pads [2-5] image in chosen direction (25% / 50%), caps working canvas
      to <= 1.5 MP snapped to 16, applies green RGB(0,255,0) ReferenceLatent +
      'Fill the green spaces according to the image'.
      9B works natively with NO extra LoRA required; 4B uses optional Apache-2.0 fal LoRA.
    """

    @classmethod
    def INPUT_TYPES(cls):
        loras = _get_lora_list()
        return {
            "required": {
                "mode": ([
                    "1: [T2I] New Generation (Empty Canvas)",
                    "2: [I2I] Image Remix (From LoadImage)",
                    "3: [Inpaint] Mask Inpainting (From LoadImage + Mask)",
                    "4: [Outpaint] Canvas Expand (From LoadImage)",
                ], {"default": "1: [T2I] New Generation (Empty Canvas)"}),
                "model": ("MODEL",),
                "clip": ("CLIP",),
                "vae": ("VAE",),
                "base_positive": ("CONDITIONING",),
                "base_negative": ("CONDITIONING",),
                "outpaint_direction": (["Right", "Left", "Top", "Bottom", "All"], {"default": "Right"}),
                "outpaint_size": (["25%", "50%"], {"default": "50%"}),
                "lora_4b": (loras, {"default": _find_lora_match(loras, "LyNiaZ53", "flux-outpaint-lora")}),
                "lora_9b_optional": (loras, {"default": NO_LORA}),
            },
            "optional": {
                "image": ("IMAGE", {"lazy": True}),
                "model_tier": ("STRING", {"default": "9B"}),
            },
        }

    RETURN_TYPES = ("LATENT", "MODEL", "CONDITIONING", "CONDITIONING", "OUTPAINT_META")
    RETURN_NAMES = ("outpaint_latent", "model_out", "positive_out", "negative_out", "outpaint_meta")
    FUNCTION = "prepare"
    CATEGORY = "FLUX.2 Pro Studio"

    def check_lazy_status(self, mode, **kwargs):
        if str(mode).startswith("4:") and kwargs.get("image") is None:
            return ["image"]
        return []

    def prepare(
        self,
        mode: str,
        model,
        clip,
        vae,
        base_positive,
        base_negative,
        outpaint_direction: str = "Right",
        outpaint_size: str = "50%",
        lora_4b: str = NO_LORA,
        lora_9b_optional: str = NO_LORA,
        image=None,
        model_tier: str = "9B",
    ):
        if not str(mode).startswith("4:"):
            # Pass-through for Modes 1-3 (dummy latent never requested by lazy ModeSwitch)
            return ({"samples": torch.zeros([1, 128, 16, 16], device="cpu")}, model, base_positive, base_negative, None)

        if image is None:
            raise ValueError("[FLUX.2 Outpaint] Load an image in [2-5] before running Outpaint.")

        import cv2

        detected_4b = _detect_is_4b_model(model)
        is_4b = detected_4b if detected_4b is not None else str(model_tier).startswith("4B")
        out_model = model
        if is_4b:
            if not lora_4b or lora_4b == NO_LORA:
                raise ValueError(f"[FLUX.2 Outpaint] {OUTPAINT_4B_GUIDE}")
            out_model = _apply_lora_model_only(model, lora_4b, 1.0)
        elif lora_9b_optional and lora_9b_optional != NO_LORA:
            out_model = _apply_lora_model_only(model, lora_9b_optional, 1.0)

        src_np = np.clip(image[0, :, :, :3].detach().cpu().numpy() * 255.0, 0, 255).astype(np.uint8)
        H, W = src_np.shape[:2]
        pct = 0.25 if "25" in str(outpaint_size) else 0.50

        if outpaint_direction == "Right":
            pl, pr, pt, pb = 0, int(round(W * pct)), 0, 0
        elif outpaint_direction == "Left":
            pl, pr, pt, pb = int(round(W * pct)), 0, 0, 0
        elif outpaint_direction == "Top":
            pl, pr, pt, pb = 0, 0, int(round(H * pct)), 0
        elif outpaint_direction == "Bottom":
            pl, pr, pt, pb = 0, 0, 0, int(round(H * pct))
        else:
            pl = pr = int(round(W * pct))
            pt = pb = int(round(H * pct))

        tw, th = W + pl + pr, H + pt + pb
        scale = min(1.0, math.sqrt(float(MAX_OUTPAINT_PIXELS) / max(1.0, float(tw * th))))
        ww = max(256, int(round(tw * scale / 16.0)) * 16)
        wh = max(256, int(round(th * scale / 16.0)) * 16)

        sx, sy = ww / float(tw), wh / float(th)
        wpl, wpt = int(round(pl * sx)), int(round(pt * sy))
        wW = max(16, int(round(W * sx)))
        wH = max(16, int(round(H * sy)))
        # Clamp inside working canvas
        wW = min(wW, ww - wpl)
        wH = min(wH, wh - wpt)

        src_rs = cv2.resize(src_np, (wW, wH), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR)
        canvas = np.zeros((wh, ww, 3), dtype=np.uint8)
        canvas[:, :] = (0, 255, 0)
        canvas[wpt:wpt + wH, wpl:wpl + wW] = src_rs

        canvas_t = torch.from_numpy(canvas.astype(np.float32) / 255.0).unsqueeze(0)
        ref_lat = {"samples": vae.encode(canvas_t)}

        if is_4b or (lora_9b_optional and lora_9b_optional != NO_LORA):
            prompt_txt = "Fill the green spaces according to the image"
        else:
            prompt_txt = (
                "Replace every solid bright green border area by seamlessly extending the photograph outward, "
                "continuing the exact lighting, subject, architecture, colors, textures, and perspective naturally. "
                "No green background, no flat green border, no visible seam."
            )
        pos_out = clip.encode_from_tokens_scheduled(clip.tokenize(prompt_txt))
        neg_out = clip.encode_from_tokens_scheduled(clip.tokenize(""))
        pos_out = _append_reference_latent(pos_out, ref_lat)
        neg_out = _append_reference_latent(neg_out, ref_lat)

        empty_lat = {"samples": torch.zeros([1, 128, wh // 16, ww // 16], device="cpu")}
        meta = {
            "src_np": src_np,
            "pl": pl,
            "pt": pt,
            "W": W,
            "H": H,
            "tw": tw,
            "th": th,
            "feather": 20,
        }
        LOGGER.info(
            "[FLUX.2 Outpaint] %s %s (%dx%d -> work %dx%d, final %dx%d, lora=%s)",
            outpaint_direction, outpaint_size, W, H, ww, wh, tw, th,
            lora_4b if is_4b else (lora_9b_optional if lora_9b_optional != NO_LORA else "none (native 9B)"),
        )
        return (empty_lat, out_model, pos_out, neg_out, meta)


class Flux2StudioOutpaintComposite:
    """Matches expanded outer region color/brightness per-side in Lab space and applies
    smooth inward feather (5% of short side) so rectangular borders disappear while
    preserving bit-exact original pixels inside the inner core (MAE 0.0).
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "generated_image": ("IMAGE",),
            },
            "optional": {
                "outpaint_meta": ("OUTPAINT_META",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "composite"
    CATEGORY = "FLUX.2 Pro Studio"

    @staticmethod
    def _smooth_1d_profile(src_strip: np.ndarray, gen_strip: np.ndarray, axis_depth: int) -> np.ndarray:
        """Compute robust smoothed Lab delta (src - gen) along one expanded edge."""
        import cv2

        d_raw = np.median(src_strip - gen_strip, axis=axis_depth)  # (L, 3)
        d_med = np.median(d_raw, axis=0)
        d_clamped = d_med + np.clip(d_raw - d_med, -6.0, 6.0)
        edge_len = int(d_clamped.shape[0])
        sigma = max(32.0, edge_len * 0.12)
        ksize = int(min(max(3, round(sigma * 4.0) | 1), max(3, (edge_len // 2) * 2 - 1)))
        if ksize >= 3 and edge_len >= 5:
            d_smooth = cv2.GaussianBlur(
                d_clamped.reshape(edge_len, 1, 3).astype(np.float32),
                (1, ksize),
                sigmaX=0.0,
                sigmaY=sigma,
                borderType=cv2.BORDER_REFLECT_101,
            ).reshape(edge_len, 3)
        else:
            d_smooth = np.repeat(d_med[None, :], edge_len, axis=0).astype(np.float32)
        d_smooth[:, 0] = np.clip(d_smooth[:, 0], -20.0, 20.0)
        d_smooth[:, 1] = np.clip(d_smooth[:, 1], -15.0, 15.0)
        d_smooth[:, 2] = np.clip(d_smooth[:, 2], -15.0, 15.0)
        return d_smooth.astype(np.float32)

    def composite(self, generated_image, outpaint_meta=None):
        if outpaint_meta is None:
            return (generated_image,)

        import cv2

        src_np = outpaint_meta["src_np"].astype(np.float32)
        pl, pt = int(outpaint_meta["pl"]), int(outpaint_meta["pt"])
        W, H = int(outpaint_meta["W"]), int(outpaint_meta["H"])
        tw, th = int(outpaint_meta["tw"]), int(outpaint_meta["th"])
        pr = max(0, tw - pl - W)
        pb = max(0, th - pt - H)

        gen_np = np.clip(generated_image[0, :, :, :3].detach().cpu().numpy() * 255.0, 0, 255).astype(np.float32)
        if gen_np.shape[1] != tw or gen_np.shape[0] != th:
            gen_np = cv2.resize(gen_np, (tw, th), interpolation=cv2.INTER_LANCZOS4)

        has_l = pl > 0
        has_r = pr > 0
        has_t = pt > 0
        has_b = pb > 0
        if not (has_l or has_r or has_t or has_b):
            out_t = torch.from_numpy(np.clip(src_np / 255.0, 0.0, 1.0).astype(np.float32)).unsqueeze(0)
            return (out_t,)

        # 1. Per-side smooth CIE Lab color & brightness matching
        src_lab = cv2.cvtColor(np.clip(src_np / 255.0, 0.0, 1.0).astype(np.float32), cv2.COLOR_RGB2LAB)
        gen_lab = cv2.cvtColor(np.clip(gen_np / 255.0, 0.0, 1.0).astype(np.float32), cv2.COLOR_RGB2LAB)

        band = max(12, min(40, int(round(min(W, H) * 0.025))))
        guard = 4

        edge_profiles: dict[str, np.ndarray] = {}
        if has_l:
            b_out = min(band, max(1, pl - guard))
            b_in = min(band, max(1, W - guard))
            g_x0 = max(0, pl - guard - b_out)
            g_x1 = max(g_x0 + 1, pl - guard) if pl > guard else max(1, pl)
            s_x0 = min(W - 1, guard)
            s_x1 = min(W, s_x0 + b_in)
            edge_profiles["L"] = self._smooth_1d_profile(src_lab[:, s_x0:s_x1, :], gen_lab[pt:pt + H, g_x0:g_x1, :], axis_depth=1)
        if has_r:
            b_out = min(band, max(1, pr - guard))
            b_in = min(band, max(1, W - guard))
            g_x0 = min(tw - 1, pl + W + guard) if pr > guard else pl + W
            g_x1 = min(tw, g_x0 + b_out)
            s_x1 = max(1, W - guard)
            s_x0 = max(0, s_x1 - b_in)
            edge_profiles["R"] = self._smooth_1d_profile(src_lab[:, s_x0:s_x1, :], gen_lab[pt:pt + H, g_x0:g_x1, :], axis_depth=1)
        if has_t:
            b_out = min(band, max(1, pt - guard))
            b_in = min(band, max(1, H - guard))
            g_y0 = max(0, pt - guard - b_out)
            g_y1 = max(g_y0 + 1, pt - guard) if pt > guard else max(1, pt)
            s_y0 = min(H - 1, guard)
            s_y1 = min(H, s_y0 + b_in)
            edge_profiles["T"] = self._smooth_1d_profile(src_lab[s_y0:s_y1, :, :], gen_lab[g_y0:g_y1, pl:pl + W, :], axis_depth=0)
        if has_b:
            b_out = min(band, max(1, pb - guard))
            b_in = min(band, max(1, H - guard))
            g_y0 = min(th - 1, pt + H + guard) if pb > guard else pt + H
            g_y1 = min(th, g_y0 + b_out)
            s_y1 = max(1, H - guard)
            s_y0 = max(0, s_y1 - b_in)
            edge_profiles["B"] = self._smooth_1d_profile(src_lab[s_y0:s_y1, :, :], gen_lab[g_y0:g_y1, pl:pl + W, :], axis_depth=0)

        if len(edge_profiles) == 1:
            side_key, prof = next(iter(edge_profiles.items()))
            delta_2d = np.zeros((th, tw, 3), dtype=np.float32)
            if side_key in ("L", "R"):
                delta_2d[:, :, :] = prof[:, None, :]
            else:
                delta_2d[:, :, :] = prof[None, :, :]
        else:
            # Smooth 2D inverse-squared-distance interpolation at 1/4 resolution
            ds = 4
            sw = max(8, int(round(tw / ds)))
            sh = max(8, int(round(th / ds)))
            xs = (np.arange(sw, dtype=np.float32) + 0.5) * (tw / float(sw))
            ys = (np.arange(sh, dtype=np.float32) + 0.5) * (th / float(sh))
            XX, YY = np.meshgrid(xs, ys)
            yc = np.clip(np.round(YY - pt).astype(np.int32), 0, H - 1)
            xc = np.clip(np.round(XX - pl).astype(np.int32), 0, W - 1)
            eps2 = 16.0 * 16.0

            w_sum = np.zeros((sh, sw), dtype=np.float32)
            d_acc = np.zeros((sh, sw, 3), dtype=np.float32)

            if "L" in edge_profiles:
                dy = np.maximum(0.0, np.maximum(pt - YY, YY - (pt + H - 1)))
                dx = XX - pl
                wt = 1.0 / (dx * dx + dy * dy + eps2)
                d_acc += edge_profiles["L"][yc] * wt[:, :, None]
                w_sum += wt
            if "R" in edge_profiles:
                dy = np.maximum(0.0, np.maximum(pt - YY, YY - (pt + H - 1)))
                dx = XX - (pl + W - 1)
                wt = 1.0 / (dx * dx + dy * dy + eps2)
                d_acc += edge_profiles["R"][yc] * wt[:, :, None]
                w_sum += wt
            if "T" in edge_profiles:
                dx = np.maximum(0.0, np.maximum(pl - XX, XX - (pl + W - 1)))
                dy = YY - pt
                wt = 1.0 / (dx * dx + dy * dy + eps2)
                d_acc += edge_profiles["T"][xc] * wt[:, :, None]
                w_sum += wt
            if "B" in edge_profiles:
                dx = np.maximum(0.0, np.maximum(pl - XX, XX - (pl + W - 1)))
                dy = YY - (pt + H - 1)
                wt = 1.0 / (dx * dx + dy * dy + eps2)
                d_acc += edge_profiles["B"][xc] * wt[:, :, None]
                w_sum += wt

            d_small = d_acc / np.maximum(w_sum[:, :, None], 1e-8)
            d_small = cv2.GaussianBlur(d_small, (0, 0), sigmaX=4.0, sigmaY=4.0, borderType=cv2.BORDER_REFLECT_101)
            delta_2d = cv2.resize(d_small, (tw, th), interpolation=cv2.INTER_LINEAR)

        gen_matched_lab = gen_lab + delta_2d
        gen_matched_lab[:, :, 0] = np.clip(gen_matched_lab[:, :, 0], 0.0, 100.0)
        gen_matched_lab[:, :, 1] = np.clip(gen_matched_lab[:, :, 1], -127.0, 127.0)
        gen_matched_lab[:, :, 2] = np.clip(gen_matched_lab[:, :, 2], -127.0, 127.0)
        gen_matched = np.clip(cv2.cvtColor(gen_matched_lab.astype(np.float32), cv2.COLOR_LAB2RGB) * 255.0, 0.0, 255.0)

        # 2. Expanded inward cosine feather (5% of short side) — core remains exact MAE 0.0
        f = max(20, int(round(min(W, H) * 0.05)))
        in_l = min(f, W // 4) if has_l else 0
        in_r = min(f, W // 4) if has_r else 0
        in_t = min(f, H // 4) if has_t else 0
        in_b = min(f, H // 4) if has_b else 0

        alpha_x = np.zeros((tw,), dtype=np.float32)
        if W > 0:
            ax_in = np.ones((W,), dtype=np.float32)
            if in_l > 0:
                t = (np.arange(in_l, dtype=np.float32) + 0.5) / float(in_l)
                ax_in[:in_l] = 0.5 - 0.5 * np.cos(math.pi * t)
            if in_r > 0:
                t = (np.arange(in_r, dtype=np.float32) + 0.5) / float(in_r)
                ax_in[W - in_r:] = np.minimum(ax_in[W - in_r:], 0.5 + 0.5 * np.cos(math.pi * t))
            alpha_x[pl:pl + W] = ax_in

        alpha_y = np.zeros((th,), dtype=np.float32)
        if H > 0:
            ay_in = np.ones((H,), dtype=np.float32)
            if in_t > 0:
                t = (np.arange(in_t, dtype=np.float32) + 0.5) / float(in_t)
                ay_in[:in_t] = 0.5 - 0.5 * np.cos(math.pi * t)
            if in_b > 0:
                t = (np.arange(in_b, dtype=np.float32) + 0.5) / float(in_b)
                ay_in[H - in_b:] = np.minimum(ay_in[H - in_b:], 0.5 + 0.5 * np.cos(math.pi * t))
            alpha_y[pt:pt + H] = ay_in

        alpha = alpha_y[:, None] * alpha_x[None, :]
        src_canvas = np.zeros((th, tw, 3), dtype=np.float32)
        src_canvas[pt:pt + H, pl:pl + W] = src_np
        out = src_canvas * alpha[:, :, None] + gen_matched * (1.0 - alpha[:, :, None])

        out_t = torch.from_numpy(np.clip(out / 255.0, 0.0, 1.0).astype(np.float32)).unsqueeze(0)
        return (out_t,)
