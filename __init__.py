from .flux2_v2_modules import (
    Flux2Studio3DStage,
    Flux2StudioDepthMannequin3D,
    Flux2StudioOutpaintComposite,
    Flux2StudioOutpaintPrep,
)
from .sage_fallback import ensure_sageattention_safe_fallback
from .studio_controllers import (
    Flux2StudioDetailDaemonPatcher,
    Flux2StudioEngineCockpit,
    Flux2StudioFinalSaveGate,
    Flux2StudioModeSwitch,
    Flux2StudioOptionalRoute,
    Flux2StudioPreviewPolishSwitch,
    Flux2StudioQualityMaster,
    Flux2StudioResolutionSelector,
    Flux2StudioSeedVariance,
    Flux2StudioVRAMCleanup,
)

try:
    ensure_sageattention_safe_fallback()
except Exception:
    pass

WEB_DIRECTORY = "./web"

NODE_CLASS_MAPPINGS = {
    "Flux2StudioEngineCockpit": Flux2StudioEngineCockpit,
    "Flux2StudioModeSwitch": Flux2StudioModeSwitch,
    "Flux2StudioResolutionSelector": Flux2StudioResolutionSelector,
    "Flux2StudioPreviewPolishSwitch": Flux2StudioPreviewPolishSwitch,
    "Flux2StudioFinalSaveGate": Flux2StudioFinalSaveGate,
    "Flux2StudioDetailDaemonPatcher": Flux2StudioDetailDaemonPatcher,
    "Flux2StudioQualityMaster": Flux2StudioQualityMaster,
    "Flux2StudioVRAMCleanup": Flux2StudioVRAMCleanup,
    "Flux2StudioSeedVariance": Flux2StudioSeedVariance,
    "Flux2StudioOptionalRoute": Flux2StudioOptionalRoute,
    "Flux2StudioDepthMannequin3D": Flux2StudioDepthMannequin3D,
    "Flux2Studio3DStage": Flux2Studio3DStage,
    "Flux2StudioOutpaintPrep": Flux2StudioOutpaintPrep,
    "Flux2StudioOutpaintComposite": Flux2StudioOutpaintComposite,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Flux2StudioEngineCockpit": "FLUX.2 Studio Engine Cockpit (9B / 4B · Speed · Multi-Refine)",
    "Flux2StudioModeSwitch": "FLUX.2 Studio Mode Switch (T2I / I2I / Inpaint / Outpaint)",
    "Flux2StudioResolutionSelector": "FLUX.2 Studio Resolution Preset Selector",
    "Flux2StudioPreviewPolishSwitch": "FLUX.2 Studio 4-Stage Preview & Polish Switch",
    "Flux2StudioFinalSaveGate": "FLUX.2 Studio Smart Final Save Gate",
    "Flux2StudioDetailDaemonPatcher": "FLUX.2 Studio Detail Daemon Patcher",
    "Flux2StudioQualityMaster": "FLUX.2 Studio Quality Master Finisher",
    "Flux2StudioVRAMCleanup": "FLUX.2 Studio VRAM Cleanup Pass-Through",
    "Flux2StudioSeedVariance": "FLUX.2 Studio Seed Variance Enhancer",
    "Flux2StudioOptionalRoute": "FLUX.2 Studio Optional Branch Router",
    "Flux2StudioDepthMannequin3D": "FLUX.2 Studio 3D Depth Mannequin (MIT)",
    "Flux2Studio3DStage": "FLUX.2 Studio 3D Virtual Camera & Light Stage",
    "Flux2StudioOutpaintPrep": "FLUX.2 Studio Outpaint Canvas Prep (Green Fill)",
    "Flux2StudioOutpaintComposite": "FLUX.2 Studio Outpaint Original Pixel Composite",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
