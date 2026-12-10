from .sage_fallback import ensure_sageattention_safe_fallback
from .studio_controllers import (
    Flux2StudioDetailDaemonPatcher,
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
    "Flux2StudioModeSwitch": Flux2StudioModeSwitch,
    "Flux2StudioResolutionSelector": Flux2StudioResolutionSelector,
    "Flux2StudioPreviewPolishSwitch": Flux2StudioPreviewPolishSwitch,
    "Flux2StudioFinalSaveGate": Flux2StudioFinalSaveGate,
    "Flux2StudioDetailDaemonPatcher": Flux2StudioDetailDaemonPatcher,
    "Flux2StudioQualityMaster": Flux2StudioQualityMaster,
    "Flux2StudioVRAMCleanup": Flux2StudioVRAMCleanup,
    "Flux2StudioSeedVariance": Flux2StudioSeedVariance,
    "Flux2StudioOptionalRoute": Flux2StudioOptionalRoute,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Flux2StudioModeSwitch": "FLUX.2 Studio Mode Switch (T2I / I2I / Inpaint)",
    "Flux2StudioResolutionSelector": "FLUX.2 Studio Resolution Preset Selector",
    "Flux2StudioPreviewPolishSwitch": "FLUX.2 Studio 4-Stage Preview & Polish Switch",
    "Flux2StudioFinalSaveGate": "FLUX.2 Studio Smart Final Save Gate",
    "Flux2StudioDetailDaemonPatcher": "FLUX.2 Studio Detail Daemon Patcher",
    "Flux2StudioQualityMaster": "FLUX.2 Studio Quality Master Finisher",
    "Flux2StudioVRAMCleanup": "FLUX.2 Studio VRAM Cleanup Pass-Through",
    "Flux2StudioSeedVariance": "FLUX.2 Studio Seed Variance Enhancer",
    "Flux2StudioOptionalRoute": "FLUX.2 Studio Optional Branch Router",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
