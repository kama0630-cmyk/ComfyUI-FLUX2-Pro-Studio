import { app } from "../../scripts/app.js";

const MODE_BUTTONS = [
    {
        label: "1. Fast Preview",
        sub: "Draft Roll (Skip Save)",
        activeBg: "#1d6fd6",
        border: "#66b2ff",
        nodeColor: "#1a5fb4",
        nodeBg: "#102845",
    },
    {
        label: "2. Instant Save",
        sub: "0s Skip & Save Draft",
        activeBg: "#1a9c5b",
        border: "#5ce09e",
        nodeColor: "#1b7a4a",
        nodeBg: "#0f3321",
    },
    {
        label: "3. Polish & Save",
        sub: "Run Enabled Zones Only",
        activeBg: "#d48806",
        border: "#ffd666",
        nodeColor: "#b57600",
        nodeBg: "#3b2800",
    },
    {
        label: "4. External Image",
        sub: "Polish LoadImage Input",
        activeBg: "#8842c8",
        border: "#d3adf7",
        nodeColor: "#6e32a8",
        nodeBg: "#28143d",
    },
];

const RESOLUTION_CARDS = [
    { title: "3:4 Portrait", dim: "896x1152", w: 896, h: 1152, match: "896 x 1152" },
    { title: "2:3 Full-Body", dim: "896x1344", w: 896, h: 1344, match: "896 x 1344" },
    { title: "9:16 Vertical", dim: "768x1344", w: 768, h: 1344, match: "768 x 1344" },
    { title: "1:1 Square", dim: "1024x1024", w: 1024, h: 1024, match: "1024 x 1024" },
    { title: "4:3 Classic", dim: "1152x896", w: 1152, h: 896, match: "1152 x 896" },
    { title: "3:2 Wide", dim: "1216x832", w: 1216, h: 832, match: "1216 x 832" },
    { title: "16:9 Cinema", dim: "1344x768", w: 1344, h: 768, match: "1344 x 768" },
    { title: "Custom", dim: "Manual Size", w: 0, h: 0, match: "Custom", isCustom: true },
];

const ASPECT_MAP = {
    "896x1152": "3:4",
    "832x1216": "9:16",
    "896x1344": "2:3",
    "960x1440": "2:3",
    "768x1344": "9:16",
    "1024x1344": "3:4",
    "1024x1024": "1:1",
    "1152x896": "4:3",
    "1216x832": "3:2",
    "1344x1024": "4:3",
    "1344x768": "16:9",
    "1536x640": "21:9",
    "1600x400": "4:1",
};

const AIO_BUTTONS = [
    { label: "T2I New", sub: "Empty Latent", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "I2I Remix", sub: "From LoadImage", activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "Inpaint", sub: "Mask Edit", activeBg: "#8842c8", border: "#d3adf7" },
    { label: "Outpaint", sub: "Canvas Expand", activeBg: "#d48806", border: "#ffd666" },
];

const AIO_BUTTONS_KO = [
    { label: "T2I 생성", sub: "빈 캔버스", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "I2I 리믹스", sub: "이미지 변환", activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "인페인트", sub: "마스크 편집", activeBg: "#8842c8", border: "#d3adf7" },
    { label: "화면 넓히기", sub: "원본 픽셀 보존", activeBg: "#d48806", border: "#ffd666" },
];

const OUTPAINT_DIRS = [
    { val: "Left", en: "Left", ko: "왼쪽" },
    { val: "Right", en: "Right", ko: "오른쪽" },
    { val: "Top", en: "Top", ko: "위" },
    { val: "Bottom", en: "Bottom", ko: "아래" },
    { val: "All", en: "All", ko: "전체" },
];

const OUTPAINT_SIZES = ["25%", "50%"];

const REFINE_PARTS = [
    { key: "face", tag: "[4-1", detPrefix: "[4-1b]", en: "Face", ko: "얼굴", light: 0.18, normal: 0.26, strong: 0.36 },
    { key: "eyes", tag: "[4-2", detPrefix: "[4-2b]", en: "Eyes", ko: "눈", light: 0.16, normal: 0.24, strong: 0.34 },
    { key: "hands", tag: "[4-3", detPrefix: "[4-3b]", en: "Hands", ko: "손", light: 0.22, normal: 0.30, strong: 0.42 },
    { key: "feet", tag: "[4-4", detPrefix: "[4-4b]", en: "Feet", ko: "발", light: 0.22, normal: 0.30, strong: 0.42 },
];

const REFINE_STRENGTHS = [
    { key: "light", en: "Light", ko: "약하게", bg: "#1a7a6d", bd: "#5ce0cf" },
    { key: "normal", en: "Normal", ko: "보통", bg: "#2b6cb0", bd: "#66b2ff" },
    { key: "strong", en: "Strong", ko: "강하게", bg: "#b85c00", bd: "#ffd666" },
];

function numOr(val, fallback) {
    if (val === null || val === undefined || val === "") return fallback;
    const n = Number(val);
    return Number.isFinite(n) ? n : fallback;
}

function findZoneNodes(graph, tagPrefix) {
    const out = [];
    if (!graph?._nodes) return out;
    for (const n of graph._nodes) {
        const title = String(n?.title || "");
        if (title.includes(tagPrefix)) {
            out.push(n);
        }
    }
    return out;
}

function findDetailerNode(graph, detPrefix) {
    if (!graph?._nodes) return null;
    return graph._nodes.find((n) => String(n?.title || "").startsWith(detPrefix)) || null;
}

function isZoneActive(graph, part) {
    const det = findDetailerNode(graph, part.detPrefix);
    return det ? det.mode === 0 : false;
}

function setZoneActive(graph, part, on) {
    const targetMode = on ? 0 : 4;
    for (const zn of findZoneNodes(graph, part.tag)) {
        if (zn.mode !== targetMode) {
            zn.mode = targetMode;
            zn.setDirtyCanvas?.(true, true);
        }
    }
}

function detectRefineStrengthPreset(graph) {
    let matched = null;
    for (const p of REFINE_PARTS) {
        const det = findDetailerNode(graph, p.detPrefix);
        const dw = det?.widgets?.find((w) => w.name === "denoise");
        if (!dw) continue;
        const v = Number(dw.value);
        let pKey = "custom";
        if (Math.abs(v - p.light) < 0.006) pKey = "light";
        else if (Math.abs(v - p.normal) < 0.006) pKey = "normal";
        else if (Math.abs(v - p.strong) < 0.006) pKey = "strong";
        if (matched === null) matched = pKey;
        else if (matched !== pKey) return "custom";
    }
    return matched || "normal";
}

function applyRefineStrengthPreset(graph, presetKey) {
    for (const p of REFINE_PARTS) {
        const det = findDetailerNode(graph, p.detPrefix);
        const dw = det?.widgets?.find((w) => w.name === "denoise");
        if (dw && p[presetKey] !== undefined) {
            dw.value = p[presetKey];
            dw.callback?.(dw.value);
            det.setDirtyCanvas?.(true, true);
        }
    }
}

function findNodeByType(graph, typeName) {
    if (!graph?._nodes) return null;
    return graph._nodes.find((n) => n?.type === typeName) || null;
}

const ENGINE_MODEL_BTNS = [
    { label: "9B Realistic", sub: "Default / Non-Comm", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "4B Fast", sub: "Apache-2.0 Comm", activeBg: "#1a9c5b", border: "#5ce09e" },
];

const ENGINE_SPEED_BTNS = [
    { label: "Realistic, 10 steps", sub: "CFG 1.8 / More texture", activeBg: "#d48806", border: "#ffd666" },
    { label: "Fast, 4 steps", sub: "CFG 1.0 / Much quicker", activeBg: "#0e8fa8", border: "#66e0f5" },
];

const ENGINE_FACE_BTNS = [
    { label: "Face Refine: OFF", sub: "Zone 4-1 Bypassed", activeBg: "#4a5568", border: "#a0aec0" },
    { label: "Face Refine: ON", sub: "Zone 4-1 Active", activeBg: "#8842c8", border: "#d3adf7" },
];

const ENGINE_MODEL_BTNS_KO = [
    { label: "9B 사실적", sub: "기본 · 비상업", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "4B 고속", sub: "Apache-2.0 상업", activeBg: "#1a9c5b", border: "#5ce09e" },
];

const ENGINE_SPEED_BTNS_KO = [
    { label: "사실적 10단계", sub: "CFG 1.8 · 질감 강조", activeBg: "#d48806", border: "#ffd666" },
    { label: "빠른 4단계", sub: "CFG 1.0 · 초고속", activeBg: "#0e8fa8", border: "#66e0f5" },
];

const ENGINE_FACE_BTNS_KO = [
    { label: "얼굴 보정: 끔", sub: "4-1 구역 꺼짐", activeBg: "#4a5568", border: "#a0aec0" },
    { label: "얼굴 보정: 켬", sub: "4-1 구역 활성", activeBg: "#8842c8", border: "#d3adf7" },
];

function setWidgetVisible(w, visible) {
    if (!w) return;
    if (w._origComputeSize === undefined) w._origComputeSize = w.computeSize;
    if (w._origDraw === undefined) w._origDraw = w.draw;
    if (visible) {
        w.hidden = false;
        w.computeSize = w._origComputeSize;
        w.draw = w._origDraw;
    } else {
        w.hidden = true;
        w.computeSize = () => [0, -4];
        w.draw = () => {};
    }
}

function setLinkedNodeMode(node, inputName, targetMode) {
    const linked = getLinkedOriginNode(node, inputName);
    if (linked && linked.mode !== targetMode) {
        linked.mode = targetMode;
        linked.setDirtyCanvas?.(true, true);
    }
}

function findZone41Nodes(graph) {
    const out = [];
    if (!graph?._nodes) return out;
    for (const n of graph._nodes) {
        const title = String(n?.title || "");
        if (title.startsWith("[4-1a]") || title.startsWith("[4-1b]") || title.includes("[4-1")) {
            out.push(n);
        }
    }
    return out;
}

function countActiveReferenceGroups(graph) {
    if (!graph?._nodes) return 0;
    const seen = new Set();
    for (const n of graph._nodes) {
        const title = String(n?.title || "");
        const m = title.match(/^\[(R-[123])[a-z]\]/);
        if (m && (n.mode === 0 || n.mode === undefined)) {
            seen.add(m[1]);
        }
    }
    return seen.size;
}

function getChoiceIndex(widget, prefixA) {
    const str = String(widget?.value || "");
    return str.startsWith(prefixA) ? 0 : 1;
}

function drawRoundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    if (typeof ctx.roundRect === "function") {
        ctx.roundRect(x, y, w, h, r);
    } else {
        ctx.moveTo(x + r, y);
        ctx.lineTo(x + w - r, y);
        ctx.quadraticCurveTo(x + w, y, x + w, y + r);
        ctx.lineTo(x + w, y + h - r);
        ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
        ctx.lineTo(x + r, y + h);
        ctx.quadraticCurveTo(x, y + h, x, y + h - r);
        ctx.lineTo(x, y + r);
        ctx.quadraticCurveTo(x, y, x + r, y);
    }
    ctx.closePath();
}

function getModeIndex(modeWidget) {
    if (!modeWidget) return 0;
    const values = modeWidget.options?.values || [];
    const idx = values.indexOf(modeWidget.value);
    if (idx >= 0) return idx;
    const str = String(modeWidget.value || "");
    const m = str.match(/^([1-4])\s*:/);
    return m ? Number(m[1]) - 1 : 0;
}

function syncNodeColors(node, modeWidget) {
    const idx = getModeIndex(modeWidget);
    const cfg = MODE_BUTTONS[idx] || MODE_BUTTONS[0];
    node.color = cfg.nodeColor;
    node.bgcolor = cfg.nodeBg;
}

function getLinkedOriginNode(node, inputName) {
    const g = node?.graph || app.graph;
    if (!g || !node?.inputs) return null;
    const inp = node.inputs.find((i) => i?.name === inputName);
    if (!inp || inp.link == null) return null;
    const link = g.links?.[inp.link];
    if (!link) return null;
    return g.getNodeById?.(link.origin_id) || null;
}

function unbypassNodeChain(node, inputName, followPixels = false) {
    const target = getLinkedOriginNode(node, inputName);
    if (!target) return;
    if (target.mode && target.mode !== 0) {
        target.mode = 0;
        target.setDirtyCanvas?.(true, true);
    }
    if (followPixels) {
        const srcImg = getLinkedOriginNode(target, "pixels");
        if (srcImg && srcImg.mode && srcImg.mode !== 0) {
            srcImg.mode = 0;
            srcImg.setDirtyCanvas?.(true, true);
        }
    }
}

function isCustomPresetValue(val) {
    const str = String(val || "");
    return str.includes("Custom") || !/(\d+)\s*x\s*(\d+)/i.test(str);
}

function parsePresetDims(val, wWidget, hWidget) {
    const str = String(val || "");
    if (!str.includes("Custom")) {
        const m = str.match(/(\d+)\s*x\s*(\d+)/i);
        if (m) return [Number(m[1]), Number(m[2])];
    }
    return [Number(wWidget?.value) || 896, Number(hWidget?.value) || 1152];
}

function gcd(a, b) {
    let x = Math.abs(Math.round(a));
    let y = Math.abs(Math.round(b));
    while (y) {
        [x, y] = [y, x % y];
    }
    return x || 1;
}

function formatAspect(w, h) {
    const key = `${w}x${h}`;
    if (ASPECT_MAP[key]) return ASPECT_MAP[key];
    const g = gcd(w, h);
    const rw = Math.round(w / g);
    const rh = Math.round(h / g);
    if (rw <= 24 && rh <= 24) return `${rw}:${rh}`;
    return w >= h ? `${(w / h).toFixed(2)}:1` : `1:${(h / w).toFixed(2)}`;
}

function findPresetOption(presetWidget, needle) {
    const values = presetWidget?.options?.values || [];
    return values.find((v) => String(v).includes(needle));
}

function insertWidgetAfter(node, anchorWidget, newWidget) {
    const idx = node.widgets.indexOf(anchorWidget);
    if (idx >= 0 && idx < node.widgets.length - 1) {
        node.widgets.splice(idx + 1, 0, newWidget);
    } else {
        node.widgets.push(newWidget);
    }
}

function injectScrollbookSupport() {
    if (!document.getElementById("flux2-studio-scrollbook-style")) {
        const style = document.createElement("style");
        style.id = "flux2-studio-scrollbook-style";
        style.textContent = `
            .comfy-markdown-content,
            .comfy-markdown .tiptap,
            .comfy-markdown > textarea,
            .widget-markdown textarea {
                font-size: 16px !important;
                line-height: 1.55 !important;
                padding: 10px 14px !important;
                overflow-y: auto !important;
                color: #f5f2e6 !important;
            }
            .comfy-markdown-content h1,
            .comfy-markdown .tiptap h1 {
                font-size: 20px !important;
                font-weight: 800 !important;
                color: #ffe066 !important;
                margin: 4px 0 8px 0 !important;
            }
            .comfy-markdown-content h2,
            .comfy-markdown .tiptap h2 {
                font-size: 18px !important;
                font-weight: 800 !important;
                color: #ffe066 !important;
                margin: 6px 0 8px 0 !important;
                border-bottom: 1px solid rgba(255, 224, 102, 0.3) !important;
                padding-bottom: 4px !important;
            }
            .comfy-markdown-content h3,
            .comfy-markdown .tiptap h3 {
                font-size: 16px !important;
                font-weight: 700 !important;
                color: #ffd166 !important;
                margin: 10px 0 4px 0 !important;
            }
            .comfy-markdown-content strong,
            .comfy-markdown .tiptap strong {
                color: #fff3b0 !important;
                font-weight: 700 !important;
            }
            .comfy-markdown-content ul,
            .comfy-markdown-content ol,
            .comfy-markdown .tiptap ul,
            .comfy-markdown .tiptap ol {
                padding-left: 20px !important;
                margin: 4px 0 8px 0 !important;
            }
            .comfy-markdown-content li,
            .comfy-markdown .tiptap li {
                margin: 4px 0 !important;
            }
            .comfy-markdown-content code,
            .comfy-markdown .tiptap code {
                background: rgba(255, 224, 102, 0.16) !important;
                color: #ffe680 !important;
                padding: 1px 5px !important;
                border-radius: 4px !important;
                font-size: 14px !important;
            }
            .comfy-markdown > textarea,
            .widget-markdown textarea {
                background: #2b2305 !important;
                color: #fff8dc !important;
                font-family: inherit !important;
                font-size: 15px !important;
                line-height: 1.55 !important;
            }
            .comfy-markdown-content::-webkit-scrollbar,
            .comfy-markdown .tiptap::-webkit-scrollbar,
            .comfy-markdown > textarea::-webkit-scrollbar,
            .widget-markdown textarea::-webkit-scrollbar {
                width: 8px;
            }
            .comfy-markdown-content::-webkit-scrollbar-thumb,
            .comfy-markdown .tiptap::-webkit-scrollbar-thumb,
            .comfy-markdown > textarea::-webkit-scrollbar-thumb,
            .widget-markdown textarea::-webkit-scrollbar-thumb {
                background: rgba(255, 214, 102, 0.55);
                border-radius: 4px;
            }
        `;
        document.head.appendChild(style);
    }

    if (!window.__flux2StudioScrollbookWheelAttached) {
        window.__flux2StudioScrollbookWheelAttached = true;
        document.addEventListener(
            "wheel",
            (e) => {
                const container = e.target?.closest?.(
                    ".comfy-markdown-content, .comfy-markdown > textarea, .widget-markdown textarea, .comfy-markdown, .widget-markdown"
                );
                if (!container) return;
                const scrollable =
                    container.scrollHeight > container.clientHeight
                        ? container
                        : container.querySelector?.(".comfy-markdown-content, textarea");
                if (scrollable && scrollable.scrollHeight > scrollable.clientHeight) {
                    e.stopPropagation();
                }
            },
            { capture: true, passive: true }
        );
    }
}

app.registerExtension({
    name: "Flux2ProStudio.CockpitSwitch",
    setup() {
        injectScrollbookSupport();
    },
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData?.name === "Flux2StudioPreviewPolishSwitch") {
            const origOnNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
                const node = this;
                const modeWidget = node.widgets?.find((w) => w.name === "mode");
                if (!modeWidget) return res;

                const origCallback = modeWidget.callback;
                modeWidget.callback = function () {
                    const r = origCallback ? origCallback.apply(this, arguments) : undefined;
                    if (String(modeWidget.value || "").startsWith("4:")) {
                        unbypassNodeChain(node, "external_file_image", false);
                    }
                    syncNodeColors(node, modeWidget);
                    node.setDirtyCanvas(true, true);
                    return r;
                };

                const origConfigure = node.onConfigure;
                node.onConfigure = function () {
                    const r = origConfigure ? origConfigure.apply(this, arguments) : undefined;
                    syncNodeColors(node, modeWidget);
                    return r;
                };

                const btnWidget = {
                    type: "custom_cockpit_led",
                    name: "cockpit_led_buttons",
                    serialize: false,
                    _rects: [],
                    computeSize(width) {
                        return [width, 108];
                    },
                    draw(ctx, targetNode, widgetWidth, y) {
                        if (y > 5 && this.width !== undefined) {
                            this.width = undefined;
                        }
                        const effWidth = y > 5 && targetNode?.size?.[0] ? targetNode.size[0] : widgetWidth;
                        const padX = 12;
                        const gapX = 8;
                        const gapY = 8;
                        const btnW = Math.max(80, (effWidth - padX * 2 - gapX) / 2);
                        const btnH = 46;
                        const activeIdx = getModeIndex(modeWidget);

                        this._rects = [];
                        ctx.save();

                        for (let i = 0; i < 4; i++) {
                            const col = i % 2;
                            const row = Math.floor(i / 2);
                            const bx = padX + col * (btnW + gapX);
                            const by = y + 4 + row * (btnH + gapY);
                            const cfg = MODE_BUTTONS[i];
                            const isActive = i === activeIdx;

                            this._rects.push({ idx: i, x: bx, y: by, w: btnW, h: btnH });

                            drawRoundRect(ctx, bx, by, btnW, btnH, 7);
                            ctx.fillStyle = isActive ? cfg.activeBg : "#1d232b";
                            ctx.fill();

                            ctx.lineWidth = isActive ? 2.5 : 1;
                            ctx.strokeStyle = isActive ? cfg.border : "#3a4452";
                            ctx.stroke();

                            const ledX = bx + 12;
                            const ledY = by + 15;
                            ctx.beginPath();
                            ctx.arc(ledX, ledY, isActive ? 4.5 : 3.5, 0, Math.PI * 2);
                            ctx.fillStyle = isActive ? "#ffffff" : "#556070";
                            ctx.fill();
                            if (isActive) {
                                ctx.beginPath();
                                ctx.arc(ledX, ledY, 7, 0, Math.PI * 2);
                                ctx.strokeStyle = cfg.border;
                                ctx.lineWidth = 1.5;
                                ctx.stroke();
                            }

                            ctx.textBaseline = "middle";
                            ctx.textAlign = "left";
                            ctx.font = isActive ? "bold 12.5px sans-serif" : "600 11.5px sans-serif";
                            ctx.fillStyle = isActive ? "#ffffff" : "#9aa5b4";
                            ctx.fillText(cfg.label, bx + 23, by + 16);

                            ctx.font = "10px sans-serif";
                            ctx.fillStyle = isActive ? "rgba(255,255,255,0.9)" : "#6e7a8a";
                            ctx.fillText(cfg.sub, bx + 10, by + 35);
                        }

                        ctx.restore();
                    },
                    mouse(event, pos, targetNode) {
                        if (event.type !== "pointerdown" && event.type !== "mousedown") {
                            return false;
                        }
                        const [mx, my] = pos;
                        for (const rect of this._rects) {
                            if (mx >= rect.x && mx <= rect.x + rect.w && my >= rect.y && my <= rect.y + rect.h) {
                                const values = modeWidget.options?.values || [];
                                if (values[rect.idx] !== undefined) {
                                    modeWidget.value = values[rect.idx];
                                    modeWidget.callback?.(modeWidget.value);
                                    syncNodeColors(targetNode, modeWidget);
                                    targetNode.setDirtyCanvas(true, true);
                                    return true;
                                }
                            }
                        }
                        return false;
                    },
                };

                insertWidgetAfter(node, modeWidget, btnWidget);
                syncNodeColors(node, modeWidget);
                return res;
            };
            return;
        }

        if (nodeData?.name === "Flux2StudioResolutionSelector") {
            const origOnNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
                const node = this;
                const presetWidget = node.widgets?.find((w) => w.name === "preset");
                const wWidget = node.widgets?.find((w) => w.name === "custom_width");
                const hWidget = node.widgets?.find((w) => w.name === "custom_height");
                if (!presetWidget || !wWidget || !hWidget) return res;

                const syncDimsFromPreset = () => {
                    const str = String(presetWidget.value || "");
                    if (!isCustomPresetValue(str)) {
                        const [pw, ph] = parsePresetDims(str, wWidget, hWidget);
                        wWidget.value = pw;
                        hWidget.value = ph;
                    }
                };

                const origPresetCb = presetWidget.callback;
                presetWidget.callback = function () {
                    syncDimsFromPreset();
                    const r = origPresetCb ? origPresetCb.apply(this, arguments) : undefined;
                    node.setDirtyCanvas(true, true);
                    return r;
                };

                const origConfigure = node.onConfigure;
                node.onConfigure = function () {
                    const r = origConfigure ? origConfigure.apply(this, arguments) : undefined;
                    syncDimsFromPreset();
                    return r;
                };

                const pickerWidget = {
                    type: "custom_cockpit_canvas",
                    name: "cockpit_canvas_picker",
                    serialize: false,
                    _cardRects: [],
                    _swapRect: null,
                    computeSize(width) {
                        return [width, 134];
                    },
                    draw(ctx, targetNode, widgetWidth, y) {
                        if (y > 5 && this.width !== undefined) {
                            this.width = undefined;
                        }
                        const effWidth = y > 5 && targetNode?.size?.[0] ? targetNode.size[0] : widgetWidth;
                        const padX = 12;
                        const prevX = padX;
                        const prevW = 120;
                        const boxY = y + 4;
                        const boxH = 92;

                        const [curW, curH] = parsePresetDims(presetWidget.value, wWidget, hWidget);
                        const aspectLabel = formatAspect(curW, curH);
                        const curPresetStr = String(presetWidget.value || "");
                        const isCustomMode = isCustomPresetValue(curPresetStr);

                        this._cardRects = [];
                        ctx.save();

                        drawRoundRect(ctx, prevX, boxY, prevW, boxH, 7);
                        ctx.fillStyle = "#121820";
                        ctx.fill();
                        ctx.lineWidth = 1;
                        ctx.strokeStyle = "#364659";
                        ctx.stroke();

                        const maxRW = 86;
                        const maxRH = 54;
                        const ratio = Math.max(0.2, Math.min(5.0, curW / Math.max(1, curH)));
                        let drawW = maxRW;
                        let drawH = drawW / ratio;
                        if (drawH > maxRH) {
                            drawH = maxRH;
                            drawW = drawH * ratio;
                        }
                        const rx = prevX + (prevW - drawW) / 2;
                        const ry = boxY + 8 + (maxRH - drawH) / 2;

                        drawRoundRect(ctx, rx, ry, drawW, drawH, 3);
                        ctx.fillStyle = "rgba(45, 140, 240, 0.28)";
                        ctx.fill();
                        ctx.lineWidth = 2;
                        ctx.strokeStyle = "#58b4ff";
                        ctx.stroke();

                        ctx.textAlign = "center";
                        ctx.textBaseline = "middle";
                        ctx.font = "bold 11px sans-serif";
                        ctx.fillStyle = "#e6f2ff";
                        ctx.fillText(`${curW}x${curH}`, prevX + prevW / 2, boxY + 72);
                        ctx.font = "10px sans-serif";
                        ctx.fillStyle = "#7ab8f5";
                        ctx.fillText(`Ratio ${aspectLabel}`, prevX + prevW / 2, boxY + 84);

                        const swapY = y + 100;
                        const swapH = 26;
                        this._swapRect = { x: prevX, y: swapY, w: prevW, h: swapH };
                        drawRoundRect(ctx, prevX, swapY, prevW, swapH, 6);
                        ctx.fillStyle = "#243548";
                        ctx.fill();
                        ctx.lineWidth = 1.2;
                        ctx.strokeStyle = "#4f7da8";
                        ctx.stroke();

                        ctx.font = "bold 11px sans-serif";
                        ctx.fillStyle = "#dceeff";
                        ctx.fillText("Swap W <-> H", prevX + prevW / 2, swapY + swapH / 2 + 0.5);

                        const gridX = 140;
                        const gapX = 6;
                        const gapY = 6;
                        const availW = Math.max(200, effWidth - gridX - padX);
                        const cardW = (availW - gapX * 3) / 4;
                        const cardH = 58;

                        for (let i = 0; i < RESOLUTION_CARDS.length; i++) {
                            const card = RESOLUTION_CARDS[i];
                            const col = i % 4;
                            const row = Math.floor(i / 4);
                            const cx = gridX + col * (cardW + gapX);
                            const cy = y + 4 + row * (cardH + gapY);

                            const isSelected = card.isCustom
                                ? isCustomMode
                                : !isCustomMode && curPresetStr.includes(card.match);

                            this._cardRects.push({ card, x: cx, y: cy, w: cardW, h: cardH });

                            drawRoundRect(ctx, cx, cy, cardW, cardH, 6);
                            ctx.fillStyle = isSelected ? "#1b6ec2" : "#1c222b";
                            ctx.fill();
                            ctx.lineWidth = isSelected ? 2.5 : 1;
                            ctx.strokeStyle = isSelected ? "#6cc3ff" : "#384352";
                            ctx.stroke();

                            if (!card.isCustom) {
                                const mMaxW = 18;
                                const mMaxH = 12;
                                const mr = card.w / card.h;
                                let mw = mMaxW;
                                let mh = mw / mr;
                                if (mh > mMaxH) {
                                    mh = mMaxH;
                                    mw = mh * mr;
                                }
                                const mx = cx + (cardW - mw) / 2;
                                const my = cy + 6 + (mMaxH - mh) / 2;
                                ctx.fillStyle = isSelected ? "rgba(255,255,255,0.3)" : "rgba(120,165,220,0.2)";
                                ctx.fillRect(mx, my, mw, mh);
                                ctx.lineWidth = 1;
                                ctx.strokeStyle = isSelected ? "#ffffff" : "#6f8fb5";
                                ctx.strokeRect(mx, my, mw, mh);
                            }

                            ctx.textAlign = "center";
                            ctx.textBaseline = "middle";
                            ctx.font = isSelected ? "bold 10.5px sans-serif" : "600 10.5px sans-serif";
                            ctx.fillStyle = isSelected ? "#ffffff" : "#cfd8e3";
                            ctx.fillText(card.title, cx + cardW / 2, card.isCustom ? cy + 23 : cy + 31);

                            ctx.font = "10px sans-serif";
                            ctx.fillStyle = isSelected ? "rgba(255,255,255,0.88)" : "#7e8a9a";
                            ctx.fillText(card.dim, cx + cardW / 2, card.isCustom ? cy + 41 : cy + 47);
                        }

                        ctx.restore();
                    },
                    mouse(event, pos, targetNode) {
                        if (event.type !== "pointerdown" && event.type !== "mousedown") {
                            return false;
                        }
                        const [mx, my] = pos;

                        const sr = this._swapRect;
                        if (sr && mx >= sr.x && mx <= sr.x + sr.w && my >= sr.y && my <= sr.y + sr.h) {
                            const [curW, curH] = parsePresetDims(presetWidget.value, wWidget, hWidget);
                            const newW = curH;
                            const newH = curW;
                            const found = findPresetOption(presetWidget, `${newW} x ${newH}`);
                            if (found) {
                                presetWidget.value = found;
                            } else {
                                const customOpt = findPresetOption(presetWidget, "Custom");
                                if (customOpt) presetWidget.value = customOpt;
                            }
                            wWidget.value = newW;
                            hWidget.value = newH;
                            wWidget.callback?.(wWidget.value);
                            hWidget.callback?.(hWidget.value);
                            presetWidget.callback?.(presetWidget.value);
                            targetNode.setDirtyCanvas(true, true);
                            return true;
                        }

                        for (const item of this._cardRects) {
                            if (mx >= item.x && mx <= item.x + item.w && my >= item.y && my <= item.y + item.h) {
                                const opt = findPresetOption(presetWidget, item.card.match);
                                if (opt) {
                                    presetWidget.value = opt;
                                    if (!item.card.isCustom) {
                                        wWidget.value = item.card.w;
                                        hWidget.value = item.card.h;
                                        wWidget.callback?.(wWidget.value);
                                        hWidget.callback?.(hWidget.value);
                                    }
                                    presetWidget.callback?.(presetWidget.value);
                                    targetNode.setDirtyCanvas(true, true);
                                    return true;
                                }
                            }
                        }
                        return false;
                    },
                };

                insertWidgetAfter(node, presetWidget, pickerWidget);
                return res;
            };
            return;
        }

        if (nodeData?.name === "Flux2StudioModeSwitch") {
            const origOnNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
                const node = this;
                const modeWidget = node.widgets?.find((w) => w.name === "mode");
                const dirWidget = node.widgets?.find((w) => w.name === "outpaint_direction");
                const sizeWidget = node.widgets?.find((w) => w.name === "outpaint_size");
                if (!modeWidget) return res;

                const syncOutpaintNodes = () => {
                    const mv = String(modeWidget.value || "");
                    const isOp = mv.startsWith("4:");
                    const g = node.graph || app.graph;
                    if (mv.startsWith("2:")) {
                        unbypassNodeChain(node, "i2i_latent", true);
                    } else if (mv.startsWith("3:")) {
                        unbypassNodeChain(node, "inpaint_latent", true);
                    } else if (isOp) {
                        const loadNode = g?._nodes?.find((n) => String(n?.title || "").startsWith("[2-5]"));
                        if (loadNode && loadNode.mode !== 0) {
                            loadNode.mode = 0;
                            loadNode.setDirtyCanvas?.(true, true);
                        }
                    }
                    const prep = findNodeByType(g, "Flux2StudioOutpaintPrep");
                    if (prep) {
                        const pm = prep.widgets?.find((w) => w.name === "mode");
                        const pd = prep.widgets?.find((w) => w.name === "outpaint_direction");
                        const ps = prep.widgets?.find((w) => w.name === "outpaint_size");
                        if (pm) pm.value = modeWidget.value;
                        if (pd && dirWidget) pd.value = dirWidget.value;
                        if (ps && sizeWidget) ps.value = sizeWidget.value;
                    }
                    setWidgetVisible(dirWidget, false);
                    setWidgetVisible(sizeWidget, false);
                    const targetH = isOp ? 250 : 205;
                    if (Array.isArray(node.size) && Math.abs(node.size[1] - targetH) > 4) {
                        node.setSize([node.size[0], targetH]);
                    }
                };

                const origCallback = modeWidget.callback;
                modeWidget.callback = function () {
                    const r = origCallback ? origCallback.apply(this, arguments) : undefined;
                    syncOutpaintNodes();
                    node.setDirtyCanvas(true, true);
                    return r;
                };

                const origConfigure = node.onConfigure;
                node.onConfigure = function () {
                    const r = origConfigure ? origConfigure.apply(this, arguments) : undefined;
                    syncOutpaintNodes();
                    return r;
                };

                const aioWidget = {
                    type: "custom_cockpit_aio",
                    name: "cockpit_aio_buttons",
                    serialize: false,
                    _rects: [],
                    _opRects: [],
                    computeSize(width) {
                        return [width, String(modeWidget.value || "").startsWith("4:") ? 96 : 54];
                    },
                    draw(ctx, targetNode, widgetWidth, y) {
                        if (y > 5 && this.width !== undefined) {
                            this.width = undefined;
                        }
                        const effWidth = y > 5 && targetNode?.size?.[0] ? targetNode.size[0] : widgetWidth;
                        const isKo = /[가-힣]/.test(String(targetNode?.title || ""));
                        const buttons = isKo ? AIO_BUTTONS_KO : AIO_BUTTONS;
                        const padX = 12;
                        const gapX = 6;
                        const btnW = Math.max(60, (effWidth - padX * 2 - gapX * (buttons.length - 1)) / buttons.length);
                        const btnH = 44;
                        const activeIdx = getModeIndex(modeWidget);

                        this._rects = [];
                        this._opRects = [];
                        ctx.save();

                        for (let i = 0; i < buttons.length; i++) {
                            const cfg = buttons[i];
                            const bx = padX + i * (btnW + gapX);
                            const by = y + 4;
                            const isActive = i === activeIdx;

                            this._rects.push({ idx: i, x: bx, y: by, w: btnW, h: btnH });

                            drawRoundRect(ctx, bx, by, btnW, btnH, 7);
                            ctx.fillStyle = isActive ? cfg.activeBg : "#1d232b";
                            ctx.fill();
                            ctx.lineWidth = isActive ? 2.5 : 1;
                            ctx.strokeStyle = isActive ? cfg.border : "#3a4452";
                            ctx.stroke();

                            const ledX = bx + 10;
                            const ledY = by + 15;
                            ctx.beginPath();
                            ctx.arc(ledX, ledY, isActive ? 4 : 3, 0, Math.PI * 2);
                            ctx.fillStyle = isActive ? "#ffffff" : "#556070";
                            ctx.fill();

                            ctx.textBaseline = "middle";
                            ctx.textAlign = "left";
                            ctx.font = isActive ? "bold 11.5px sans-serif" : "600 10.8px sans-serif";
                            ctx.fillStyle = isActive ? "#ffffff" : "#9aa5b4";
                            ctx.fillText(cfg.label, bx + 19, by + 15.5, btnW - 24);

                            ctx.font = "9.5px sans-serif";
                            ctx.fillStyle = isActive ? "rgba(255,255,255,0.88)" : "#6e7a8a";
                            ctx.fillText(cfg.sub, bx + 10, by + 33, btnW - 14);
                        }

                        if (activeIdx === 3 && dirWidget && sizeWidget) {
                            const ry = y + 54;
                            const rh = 34;
                            const totalW = effWidth - padX * 2;
                            const dirAreaW = totalW * 0.68;
                            const sizeAreaW = totalW * 0.29;
                            const dBtnW = (dirAreaW - 4 * 5) / 5;
                            for (let i = 0; i < OUTPAINT_DIRS.length; i++) {
                                const d = OUTPAINT_DIRS[i];
                                const dx = padX + i * (dBtnW + 5);
                                const on = dirWidget.value === d.val;
                                this._opRects.push({ kind: "dir", val: d.val, x: dx, y: ry, w: dBtnW, h: rh });
                                drawRoundRect(ctx, dx, ry, dBtnW, rh, 6);
                                ctx.fillStyle = on ? "#d48806" : "#1a2029";
                                ctx.fill();
                                ctx.strokeStyle = on ? "#ffd666" : "#3a4556";
                                ctx.lineWidth = on ? 1.8 : 1;
                                ctx.stroke();
                                ctx.textAlign = "center";
                                ctx.textBaseline = "middle";
                                ctx.font = on ? "bold 11px sans-serif" : "600 10.5px sans-serif";
                                ctx.fillStyle = on ? "#fff" : "#a8b4c4";
                                ctx.fillText(isKo ? d.ko : d.en, dx + dBtnW / 2, ry + rh / 2 + 0.5);
                            }
                            const sx0 = padX + dirAreaW + totalW * 0.03;
                            const sBtnW = (sizeAreaW - 5) / 2;
                            for (let i = 0; i < OUTPAINT_SIZES.length; i++) {
                                const sv = OUTPAINT_SIZES[i];
                                const sx = sx0 + i * (sBtnW + 5);
                                const on = String(sizeWidget.value) === sv;
                                this._opRects.push({ kind: "size", val: sv, x: sx, y: ry, w: sBtnW, h: rh });
                                drawRoundRect(ctx, sx, ry, sBtnW, rh, 6);
                                ctx.fillStyle = on ? "#1a9c5b" : "#1a2029";
                                ctx.fill();
                                ctx.strokeStyle = on ? "#5ce09e" : "#3a4556";
                                ctx.lineWidth = on ? 1.8 : 1;
                                ctx.stroke();
                                ctx.textAlign = "center";
                                ctx.textBaseline = "middle";
                                ctx.font = on ? "bold 11px sans-serif" : "600 10.5px sans-serif";
                                ctx.fillStyle = on ? "#fff" : "#a8b4c4";
                                ctx.fillText(sv, sx + sBtnW / 2, ry + rh / 2 + 0.5);
                            }
                        }

                        ctx.restore();
                    },
                    mouse(event, pos, targetNode) {
                        if (event.type !== "pointerdown" && event.type !== "mousedown") {
                            return false;
                        }
                        const [mx, my] = pos;
                        for (const rect of this._rects) {
                            if (mx >= rect.x && mx <= rect.x + rect.w && my >= rect.y && my <= rect.y + rect.h) {
                                const values = modeWidget.options?.values || [];
                                if (values[rect.idx] !== undefined) {
                                    modeWidget.value = values[rect.idx];
                                    modeWidget.callback?.(modeWidget.value);
                                    targetNode.setDirtyCanvas(true, true);
                                    return true;
                                }
                            }
                        }
                        for (const r of this._opRects) {
                            if (mx >= r.x && mx <= r.x + r.w && my >= r.y && my <= r.y + r.h) {
                                if (r.kind === "dir" && dirWidget) {
                                    dirWidget.value = r.val;
                                    dirWidget.callback?.(r.val);
                                } else if (r.kind === "size" && sizeWidget) {
                                    sizeWidget.value = r.val;
                                    sizeWidget.callback?.(r.val);
                                }
                                syncOutpaintNodes();
                                targetNode.setDirtyCanvas(true, true);
                                return true;
                            }
                        }
                        return false;
                    },
                };

                insertWidgetAfter(node, modeWidget, aioWidget);
                syncOutpaintNodes();
                return res;
            };
            return;
        }

        if (nodeData?.name === "Flux2StudioEngineCockpit") {
            const origOnNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
                const node = this;
                const modelWidget = node.widgets?.find((w) => w.name === "model_tier");
                const genWidget = node.widgets?.find((w) => w.name === "generation_mode");
                const faceWidget = node.widgets?.find((w) => w.name === "face_refine");
                const advToggle = node.widgets?.find((w) => w.name === "use_custom_sampler");
                const advSteps = node.widgets?.find((w) => w.name === "custom_steps");
                const advCfg = node.widgets?.find((w) => w.name === "custom_cfg");
                if (!modelWidget || !genWidget || !faceWidget) return res;

                const syncModelLoaders = () => {
                    const is9b = String(modelWidget.value || "").startsWith("9B");
                    setLinkedNodeMode(node, "model_9b", is9b ? 0 : 2);
                    setLinkedNodeMode(node, "clip_9b", is9b ? 0 : 2);
                    setLinkedNodeMode(node, "model_4b", is9b ? 2 : 0);
                    setLinkedNodeMode(node, "clip_4b", is9b ? 2 : 0);
                    const g = node.graph || app.graph;
                    const prep = findNodeByType(g, "Flux2StudioOutpaintPrep");
                    if (prep) {
                        const mt = prep.widgets?.find((w) => w.name === "model_tier");
                        if (mt) mt.value = is9b ? "9B" : "4B";
                    }
                    const stg = findNodeByType(g, "Flux2Studio3DStage");
                    if (stg) {
                        const dl = stg.widgets?.find((w) => w.name === "depth_lock");
                        if (!is9b && dl && dl.value) {
                            dl.value = false;
                            dl.callback?.(false);
                        }
                        stg.setDirtyCanvas?.(true, true);
                    }
                };

                const syncAdvancedDimming = () => {
                    const enabled = Boolean(advToggle?.value);
                    if (advSteps) advSteps.disabled = !enabled;
                    if (advCfg) advCfg.disabled = !enabled;
                    setWidgetVisible(modelWidget, false);
                    setWidgetVisible(genWidget, false);
                    setWidgetVisible(faceWidget, false);
                    setWidgetVisible(advSteps, enabled);
                    setWidgetVisible(advCfg, enabled);
                    const targetH = enabled ? 448 : 395;
                    if (Array.isArray(node.size) && Math.abs(node.size[1] - targetH) > 4) {
                        node.setSize([node.size[0], targetH]);
                    }
                };

                const origModelCb = modelWidget.callback;
                modelWidget.callback = function () {
                    const r = origModelCb ? origModelCb.apply(this, arguments) : undefined;
                    syncModelLoaders();
                    node.setDirtyCanvas(true, true);
                    return r;
                };

                if (advToggle) {
                    const origAdvCb = advToggle.callback;
                    advToggle.callback = function () {
                        const r = origAdvCb ? origAdvCb.apply(this, arguments) : undefined;
                        syncAdvancedDimming();
                        node.setDirtyCanvas(true, true);
                        return r;
                    };
                }

                const origConfigure = node.onConfigure;
                node.onConfigure = function () {
                    const r = origConfigure ? origConfigure.apply(this, arguments) : undefined;
                    syncModelLoaders();
                    syncAdvancedDimming();
                    // Do NOT overwrite manual detailer denoise values on reload!
                    return r;
                };

                const deckWidget = {
                    type: "custom_cockpit_engine_v2",
                    name: "cockpit_engine_led_deck",
                    serialize: false,
                    _rects: [],
                    computeSize(width) {
                        return [width, 240];
                    },
                    draw(ctx, targetNode, widgetWidth, y) {
                        if (y > 5 && this.width !== undefined) {
                            this.width = undefined;
                        }
                        const effWidth = y > 5 && targetNode?.size?.[0] ? targetNode.size[0] : widgetWidth;
                        const padX = 12;
                        const gapX = 8;
                        const rowH = 38;
                        const rowGap = 6;
                        const btnW2 = Math.max(95, (effWidth - padX * 2 - gapX) / 2);
                        const isKo = /[가-힣]/.test(String(targetNode?.title || ""));
                        const g = targetNode?.graph || app.graph;

                        const modelIdx = getChoiceIndex(modelWidget, "9B");
                        const speedIdx = getChoiceIndex(genWidget, "Realistic");
                        const activeRefs = countActiveReferenceGroups(g);
                        const shouldHintFace = activeRefs >= 2 || (modelIdx === 1 && activeRefs >= 1);
                        const faceOn = isZoneActive(g, REFINE_PARTS[0]);
                        const curStrength = detectRefineStrengthPreset(g);

                        const topRows = [
                            { key: "model", items: isKo ? ENGINE_MODEL_BTNS_KO : ENGINE_MODEL_BTNS, activeIdx: modelIdx },
                            { key: "speed", items: isKo ? ENGINE_SPEED_BTNS_KO : ENGINE_SPEED_BTNS, activeIdx: speedIdx },
                        ];

                        this._rects = [];
                        ctx.save();

                        for (let r = 0; r < topRows.length; r++) {
                            const row = topRows[r];
                            const ry = y + 4 + r * (rowH + rowGap);
                            for (let c = 0; c < 2; c++) {
                                const cfg = row.items[c];
                                const bx = padX + c * (btnW2 + gapX);
                                const isActive = c === row.activeIdx;
                                this._rects.push({ key: row.key, idx: c, x: bx, y: ry, w: btnW2, h: rowH });

                                drawRoundRect(ctx, bx, ry, btnW2, rowH, 7);
                                ctx.fillStyle = isActive ? cfg.activeBg : "#1b2129";
                                ctx.fill();
                                ctx.lineWidth = isActive ? 2.2 : 1;
                                ctx.strokeStyle = isActive ? cfg.border : "#364150";
                                ctx.stroke();

                                ctx.beginPath();
                                ctx.arc(bx + 11, ry + 13, isActive ? 4 : 3, 0, Math.PI * 2);
                                ctx.fillStyle = isActive ? "#ffffff" : "#536070";
                                ctx.fill();

                                ctx.textBaseline = "middle";
                                ctx.textAlign = "left";
                                ctx.font = isActive ? "bold 11.5px sans-serif" : "600 11px sans-serif";
                                ctx.fillStyle = isActive ? "#ffffff" : "#9aa6b5";
                                ctx.fillText(cfg.label, bx + 20, ry + 13);

                                ctx.font = "9.5px sans-serif";
                                ctx.fillStyle = isActive ? "rgba(255,255,255,0.88)" : "#6e7a8a";
                                ctx.fillText(cfg.sub, bx + 10, ry + 28);
                            }
                        }

                        // Row 3: Multi-part Refine toggles (Face | Eyes | Hands | Feet)
                        const r3y = y + 4 + 2 * (rowH + rowGap);
                        const lblW = 74;
                        ctx.textAlign = "left";
                        ctx.textBaseline = "middle";
                        ctx.font = "bold 11px sans-serif";
                        ctx.fillStyle = "#c8d4e3";
                        ctx.fillText(isKo ? "다듬기 부위" : "Refine Parts", padX + 2, r3y + 18);

                        const partAreaW = effWidth - padX * 2 - lblW;
                        const partGap = 7;
                        const partBtnW = (partAreaW - partGap * 3) / 4;
                        for (let i = 0; i < REFINE_PARTS.length; i++) {
                            const p = REFINE_PARTS[i];
                            const bx = padX + lblW + i * (partBtnW + partGap);
                            const on = isZoneActive(g, p);
                            this._rects.push({ key: "part", part: p, x: bx, y: r3y, w: partBtnW, h: 36 });
                            drawRoundRect(ctx, bx, r3y, partBtnW, 36, 7);
                            ctx.fillStyle = on ? "#7c3aed" : "#1b2129";
                            ctx.fill();
                            ctx.lineWidth = on ? 2 : 1;
                            ctx.strokeStyle = on ? "#d3adf7" : "#364150";
                            ctx.stroke();

                            ctx.beginPath();
                            ctx.arc(bx + 12, r3y + 18, on ? 4 : 3, 0, Math.PI * 2);
                            ctx.fillStyle = on ? "#ffffff" : "#536070";
                            ctx.fill();

                            ctx.textAlign = "left";
                            ctx.font = on ? "bold 11.5px sans-serif" : "600 11px sans-serif";
                            ctx.fillStyle = on ? "#fff" : "#9aa6b5";
                            ctx.fillText(isKo ? p.ko : p.en, bx + 22, r3y + 18);
                        }

                        // Row 4: Strength (Light | Normal | Strong | Custom badge)
                        const r4y = r3y + 42;
                        ctx.textAlign = "left";
                        ctx.font = "bold 11px sans-serif";
                        ctx.fillStyle = "#c8d4e3";
                        ctx.fillText(isKo ? "다듬기 세기" : "Strength", padX + 2, r4y + 18);

                        const strAreaW = effWidth - padX * 2 - lblW;
                        const sGap = 7;
                        const sBtnW = (strAreaW - sGap * 3) / 4;
                        for (let i = 0; i < REFINE_STRENGTHS.length; i++) {
                            const s = REFINE_STRENGTHS[i];
                            const bx = padX + lblW + i * (sBtnW + sGap);
                            const on = curStrength === s.key;
                            this._rects.push({ key: "strength", preset: s.key, x: bx, y: r4y, w: sBtnW, h: 36 });
                            drawRoundRect(ctx, bx, r4y, sBtnW, 36, 7);
                            ctx.fillStyle = on ? s.bg : "#1b2129";
                            ctx.fill();
                            ctx.lineWidth = on ? 2 : 1;
                            ctx.strokeStyle = on ? s.bd : "#364150";
                            ctx.stroke();

                            ctx.textAlign = "center";
                            ctx.font = on ? "bold 11.5px sans-serif" : "600 11px sans-serif";
                            ctx.fillStyle = on ? "#fff" : "#9aa6b5";
                            ctx.fillText(isKo ? s.ko : s.en, bx + sBtnW / 2, r4y + 18);
                        }
                        // Custom status pill (read-only indicator)
                        const cx0 = padX + lblW + 3 * (sBtnW + sGap);
                        const isCustom = curStrength === "custom";
                        drawRoundRect(ctx, cx0, r4y, sBtnW, 36, 7);
                        ctx.fillStyle = isCustom ? "#4a3b14" : "#141921";
                        ctx.fill();
                        ctx.lineWidth = 1;
                        ctx.strokeStyle = isCustom ? "#ffd666" : "#283240";
                        ctx.stroke();
                        ctx.textAlign = "center";
                        ctx.font = isCustom ? "bold 11px sans-serif" : "10.5px sans-serif";
                        ctx.fillStyle = isCustom ? "#ffe066" : "#5e6c7e";
                        ctx.fillText(isKo ? "직접 설정" : "Custom", cx0 + sBtnW / 2, r4y + 18);

                        // Neutral 2-line description bar
                        const hintY = r4y + 44;
                        const hintW = effWidth - padX * 2;
                        const hintH = 44;
                        drawRoundRect(ctx, padX, hintY, hintW, hintH, 6);
                        ctx.fillStyle = shouldHintFace && !faceOn ? "#2e2412" : "#151b22";
                        ctx.fill();
                        ctx.lineWidth = 1;
                        ctx.strokeStyle = shouldHintFace && !faceOn ? "#d49b28" : "#2e3947";
                        ctx.stroke();

                        ctx.textBaseline = "middle";
                        ctx.textAlign = "left";
                        ctx.font = "10.5px sans-serif";
                        ctx.fillStyle = "#dce6f2";
                        const speedHint = isKo
                            ? (speedIdx === 0
                                ? "사실적 10단계: 피부결·잔선·금속·종이 질감이 또렷합니다. (얼굴 참조는 4단계도 추천)"
                                : "빠른 4단계: 훨씬 빠르고 부드러운 표현입니다. (얼굴 참조 시 일관성 우수)")
                            : (speedIdx === 0
                                ? "Realistic, 10 steps: More texture in skin, metal, and paper. (Try 4 steps too for face refs)"
                                : "Fast, 4 steps: Much quicker and softer. (Consistent for face references)");
                        ctx.fillText(speedHint, padX + 9, hintY + 14, hintW - 18);

                        ctx.font = "10px sans-serif";
                        ctx.fillStyle = shouldHintFace && !faceOn ? "#ffd666" : "#93a3b8";
                        const faceHint = isKo
                            ? (shouldHintFace && !faceOn
                                ? "안내: 참조 2장 이상(특히 4B 다중 참조)에서는 [얼굴] 다듬기를 켜는 것을 권장합니다."
                                : "부위 버튼은 [2-7]과 양방향 동기화됩니다. 4-5 구역은 [2-7]에서만 켜세요.")
                            : (shouldHintFace && !faceOn
                                ? "Tip: Turn Face refine ON for 2+ refs (recommended for multi-ref 4B)."
                                : "Part buttons sync 2-way with [2-7]. Zone 4-5 stays in [2-7] only.");
                        ctx.fillText(faceHint, padX + 9, hintY + 31, hintW - 18);

                        ctx.restore();
                    },
                    mouse(event, pos, targetNode) {
                        if (event.type !== "pointerdown" && event.type !== "mousedown") {
                            return false;
                        }
                        const [mx, my] = pos;
                        const g = targetNode?.graph || app.graph;
                        for (const rect of this._rects) {
                            if (mx >= rect.x && mx <= rect.x + rect.w && my >= rect.y && my <= rect.y + rect.h) {
                                if (rect.key === "model") {
                                    const vals = modelWidget.options?.values || [];
                                    if (vals[rect.idx] !== undefined) {
                                        modelWidget.value = vals[rect.idx];
                                        if (rect.idx === 1) {
                                            const gvals = genWidget.options?.values || [];
                                            if (gvals[1] !== undefined) {
                                                genWidget.value = gvals[1];
                                                genWidget.callback?.(genWidget.value);
                                            }
                                        }
                                        modelWidget.callback?.(modelWidget.value);
                                        syncModelLoaders();
                                        targetNode.setDirtyCanvas(true, true);
                                        return true;
                                    }
                                } else if (rect.key === "speed") {
                                    const vals = genWidget.options?.values || [];
                                    if (vals[rect.idx] !== undefined) {
                                        genWidget.value = vals[rect.idx];
                                        genWidget.callback?.(genWidget.value);
                                        targetNode.setDirtyCanvas(true, true);
                                        return true;
                                    }
                                } else if (rect.key === "part") {
                                    const cur = isZoneActive(g, rect.part);
                                    setZoneActive(g, rect.part, !cur);
                                    if (rect.part.key === "face") {
                                        const fvals = faceWidget.options?.values || [];
                                        faceWidget.value = !cur ? fvals[1] : fvals[0];
                                    }
                                    targetNode.setDirtyCanvas(true, true);
                                    return true;
                                } else if (rect.key === "strength") {
                                    applyRefineStrengthPreset(g, rect.preset);
                                    targetNode.setDirtyCanvas(true, true);
                                    return true;
                                }
                            }
                        }
                        return false;
                    },
                };

                node.widgets.unshift(deckWidget);
                syncAdvancedDimming();
                node.color = "#162a3e";
                node.bgcolor = "#0f1924";
                return res;
            };
            return;
        }

        // Hero Interactive 3D Virtual Camera Stage + Lighting Sphere (to_agy_12 / 12_v2 / 13)
        if (nodeData?.name === "Flux2Studio3DStage") {
            const origOnNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
                const node = this;
                const getW = (nm) => node.widgets?.find((w) => w.name === nm);
                const enW = getW("enabled");
                const dlW = getW("depth_lock");
                const azW = getW("cam_azimuth");
                const elW = getW("cam_elevation");
                const dW = getW("cam_distance");
                const lazW = getW("light_azimuth");
                const lelW = getW("light_elevation");
                const sjW = getW("stage_json");
                const focalW = getW("lens_focal");
                const moodW = getW("light_mood");
                if (!enW || !azW || !elW || !dW) return res;

                let dragMode = null;
                let pills = [];
                let stageGeo = null;
                let elBarGeo = null;
                let sphereGeo = null;
                let listsOpen = false;
                let camActive = false;
                let lightActive = false;
                let gazeMode = "auto";

                const HIDE_NAMES = [
                    "enabled",
                    "depth_lock",
                    "depth_strength",
                    "cam_azimuth",
                    "cam_elevation",
                    "cam_distance",
                    "lens_focal",
                    "light_azimuth",
                    "light_elevation",
                    "light_mood",
                    "stage_json",
                    "depth_lora_name",
                    "width",
                    "height",
                ];

                const wrap180 = (deg) => (((numOr(deg, 0) + 180) % 360) + 360) % 360 - 180;

                const getEnvFlags = () => {
                    const g = node.graph || app.graph;
                    const cockpit = findNodeByType(g, "Flux2StudioEngineCockpit");
                    const mt = cockpit?.widgets?.find((w) => w.name === "model_tier");
                    const is4b = String(mt?.value || "").startsWith("4B");
                    const refsActive = countActiveReferenceGroups(g) > 0;
                    return { is4b, refsActive };
                };

                const compilePreviewCue = () => {
                    if (!enW.value) return "";
                    const cues = [];
                    const az = wrap180(azW.value);
                    const el = numOr(elW.value, 0);
                    const dist = numOr(dW.value, 2.9);
                    const laz = wrap180(lazW?.value ?? 35);
                    const lel = numOr(lelW?.value ?? 35, 35);
                    if (camActive) {
                        const aa = Math.abs(az);
                        const side = az < -15 ? "left" : az > 15 ? "right" : "";
                        if (aa >= 145) {
                            if (gazeMode === "camera" || gazeMode === "away") cues.push("seen directly from behind");
                            else cues.push("seen from behind, rear over-the-shoulder view");
                        }
                        else if (aa >= 105) cues.push(`rear three-quarter view from the ${side}`);
                        else if (aa >= 65) cues.push(`side profile view from the ${side}`);
                        else if (aa >= 20) cues.push(`front three-quarter view from the ${side}`);

                        if (el <= -18) cues.push("dramatic low angle looking steeply upward");
                        else if (el <= -7) cues.push("low angle looking upward");
                        else if (el >= 26) cues.push("high angle looking down");
                        else if (el >= 12) cues.push("slightly elevated angle");

                        if (dist < 1.55) cues.push("close-up portrait framing");
                        else if (dist < 2.15) cues.push("medium close-up framing");
                        else if (dist < 2.75) cues.push("waist-up medium shot");
                        else if (dist < 3.45) cues.push("full-body shot");
                        else cues.push("wide establishing shot");

                        if (focalW && focalW.value && focalW.value !== "Auto") cues.push(focalW.value);
                    }
                    if (gazeMode === "camera" || gazeMode === "away") {
                        const aaG = camActive ? Math.abs(az) : 0;
                        if (aaG >= 145) {
                            cues.push(
                                gazeMode === "camera"
                                    ? "looking back over the shoulder at the camera"
                                    : "back of the head toward the camera, face not visible, looking into the distance"
                            );
                        } else if (aaG >= 105) {
                            cues.push(
                                gazeMode === "camera"
                                    ? "looking back over the shoulder at the camera"
                                    : "head turned away from the camera, looking into the distance"
                            );
                        } else {
                            cues.push(
                                gazeMode === "camera"
                                    ? "looking directly at the camera"
                                    : "looking away from the camera, gaze directed off-frame"
                            );
                        }
                    }
                    if (lightActive) {
                        if (moodW && moodW.value && moodW.value !== "Auto") cues.push(moodW.value);
                        let ld = "";
                        if (Math.abs(laz) >= 130) ld = "strong backlight rim";
                        else if (laz < -25) ld = "key light from the left side";
                        else if (laz > 25) ld = "key light from the right side";
                        else ld = "soft frontal key light";
                        if (lel >= 62) ld += " from high above";
                        else if (lel <= 0) ld += " from a low angle";
                        cues.push(ld);
                    }
                    if (dlW?.value) {
                        cues.push("generate a photo using the depth map in image 1");
                    }
                    return cues.join(", ");
                };

                const syncJson = () => {
                    const { is4b, refsActive } = getEnvFlags();
                    if ((is4b || refsActive) && dlW?.value) {
                        dlW.value = false;
                    }
                    if (sjW) {
                        sjW.value = JSON.stringify({
                            cam_az: numOr(azW.value, 0),
                            cam_el: numOr(elW.value, 0),
                            cam_dist: numOr(dW.value, 2.9),
                            light_az: numOr(lazW?.value, 35),
                            light_el: numOr(lelW?.value, 35),
                            cam_active: camActive,
                            light_active: lightActive,
                            gaze: gazeMode,
                            is_4b: is4b,
                            refs_active: refsActive,
                        });
                    }
                    // Keep vibrant frame styling even when OFF (to_agy_12_v2)
                    node.color = enW.value ? "#1d5d8c" : "#223244";
                    node.bgcolor = enW.value ? "#0e1d2c" : "#111b26";
                };

                const loadStateFromJson = () => {
                    gazeMode = "auto";
                    if (sjW && typeof sjW.value === "string" && sjW.value.trim().startsWith("{")) {
                        try {
                            const st = JSON.parse(sjW.value);
                            if (typeof st.cam_active === "boolean") camActive = st.cam_active;
                            if (typeof st.light_active === "boolean") lightActive = st.light_active;
                            const gv = String(st.gaze || "auto").trim().toLowerCase();
                            if (gv === "auto" || gv === "camera" || gv === "away") gazeMode = gv;
                        } catch (_) {}
                    }
                };

                const applyListsVis = (resize = false) => {
                    for (const nm of HIDE_NAMES) {
                        setWidgetVisible(getW(nm), listsOpen);
                    }
                    if (resize) {
                        const tw = Math.max(node.size?.[0] || 1150, 1150);
                        node.setSize([tw, listsOpen ? 760 : 465]);
                    }
                    node.setDirtyCanvas?.(true, true);
                };

                const stageWidget = {
                    type: "custom_flux2_v2_3dstage",
                    name: "flux2_v2_3dstage_ui",
                    serialize: false,
                    computeSize(width) {
                        return [Math.max(width || 1120, 620), 352];
                    },
                    draw(ctx, targetNode, widgetWidth, y) {
                        const effW = y > 5 && targetNode?.size?.[0] ? targetNode.size[0] : widgetWidth || 1120;
                        const isKo = /[가-힣]/.test(String(targetNode?.title || ""));
                        const padX = 12;
                        const gap = 12;
                        const topBarH = 28;
                        const cueBarH = 24;
                        const pY = y + topBarH + 5;
                        const pH = 288;
                        const pW = Math.max(260, (effW - padX * 2 - gap) / 2);
                        const lx = padX;
                        const rx = padX + pW + gap;
                        pills = [];

                        const active = Boolean(enW.value);
                        const dLock = Boolean(dlW?.value);
                        const { is4b, refsActive } = getEnvFlags();
                        const az = numOr(azW.value, 0);
                        const el = numOr(elW.value, 0);
                        const dist = numOr(dW.value, 2.9);
                        const laz = numOr(lazW?.value, 35);
                        const lel = numOr(lelW?.value, 35);

                        const drawPill = (x, yy, w, h, label, on, bg, bd, cb, disabled = false) => {
                            drawRoundRect(ctx, x, yy, w, h, 6);
                            ctx.fillStyle = disabled ? "#171c24" : on ? bg : "#1f2938";
                            ctx.fill();
                            ctx.lineWidth = on && !disabled ? 2 : 1;
                            ctx.strokeStyle = disabled ? "#2d3542" : on ? bd : "#3f5068";
                            ctx.stroke();
                            ctx.fillStyle = disabled ? "#5c6878" : on ? "#ffffff" : "#d0dce8";
                            ctx.font = on ? "bold 11.5px sans-serif" : "600 11px sans-serif";
                            ctx.textAlign = "center";
                            ctx.textBaseline = "middle";
                            ctx.fillText(label, x + w / 2, yy + h / 2 + 0.5, w - 8);
                            if (!disabled) pills.push({ x, y: yy, w, h, cb });
                            return x + w + 6;
                        };

                        ctx.save();

                        // ---- Top Header Strip (Always Vibrant, Clear ON/OFF Badge) ----
                        drawRoundRect(ctx, lx, y + 2, effW - padX * 2, topBarH, 7);
                        ctx.fillStyle = active ? "#11334d" : "#162436";
                        ctx.fill();
                        ctx.strokeStyle = active ? "#58b4ff" : "#3a5b7c";
                        ctx.lineWidth = 1.2;
                        ctx.stroke();

                        ctx.textAlign = "left";
                        ctx.textBaseline = "middle";
                        ctx.font = "bold 13px sans-serif";
                        ctx.fillStyle = "#f0f6fc";
                        ctx.fillText(
                            isKo ? "🎥 3D 가상 무대 & 조명 구체" : "🎥 3D Virtual Camera & Light Stage",
                            lx + 12,
                            y + 17
                        );

                        // ON / OFF Master Pill
                        drawPill(
                            effW - padX - 270,
                            y + 6,
                            112,
                            22,
                            active ? (isKo ? "● 켜짐 (ON)" : "● ON") : (isKo ? "○ 꺼짐 (OFF)" : "○ OFF"),
                            active,
                            "#1a9c5b",
                            "#5ce09e",
                            () => {
                                enW.value = !Boolean(enW.value);
                                syncJson();
                            }
                        );
                        drawPill(
                            effW - padX - 152,
                            y + 6,
                            68,
                            22,
                            isKo ? "초기화" : "Reset",
                            false,
                            "#475569",
                            "#94a3b8",
                            () => {
                                enW.value = false;
                                if (dlW) dlW.value = false;
                                camActive = false;
                                lightActive = false;
                                gazeMode = "auto";
                                azW.value = 0;
                                elW.value = 0;
                                dW.value = 2.9;
                                if (lazW) lazW.value = 35;
                                if (lelW) lelW.value = 35;
                                if (focalW) focalW.value = "Auto";
                                if (moodW) moodW.value = "Auto";
                                syncJson();
                            }
                        );
                        drawPill(
                            effW - padX - 78,
                            y + 6,
                            72,
                            22,
                            listsOpen ? (isKo ? "▲ 접기" : "▲ Fold") : (isKo ? "⚙ 목록" : "⚙ Lists"),
                            listsOpen,
                            "#3f789e",
                            "#7cc0ee",
                            () => {
                                listsOpen = !listsOpen;
                                applyListsVis(true);
                            }
                        );

                        // ---- Left Panel: 3D Camera Orbit Stage + Height Drag Bar ----
                        drawRoundRect(ctx, lx, pY, pW, pH, 10);
                        ctx.fillStyle = "#0b1420";
                        ctx.fill();
                        ctx.strokeStyle = active && camActive ? "#58b4ff" : "#2f4d6d";
                        ctx.lineWidth = 1.6;
                        ctx.stroke();

                        ctx.textAlign = "left";
                        ctx.font = "bold 12.5px sans-serif";
                        ctx.fillStyle = "#e6f0fa";
                        ctx.fillText(isKo ? "카메라 구도 (드래그하면 자동 켜짐)" : "Camera Orbit (drag to enable)", lx + 12, pY + 18);
                        ctx.textAlign = "right";
                        ctx.font = "bold 12px sans-serif";
                        ctx.fillStyle = "#7cc0ee";
                        ctx.fillText(`Az ${Math.round(az)}° · El ${Math.round(el)}° · ${dist.toFixed(1)}m`, lx + pW - 12, pY + 18);

                        const fTop = pY + 28;
                        const fBot = pY + pH - 86;
                        const sH = fBot - fTop;
                        const elBarW = 46;
                        const orbitW = pW - 22 - elBarW - 10;
                        const maxHalfY = Math.max(24, sH * 0.5 - 20);
                        const maxHalfX = Math.max(40, orbitW * 0.5 - 20);
                        const sy = Math.min(orbitW * 0.045, maxHalfY / 6.85);
                        const sx = maxHalfX / 6.15;
                        stageGeo = {
                            left: lx + 10,
                            right: lx + 10 + orbitW,
                            top: fTop,
                            bot: fBot,
                            cx: lx + 10 + orbitW * 0.5,
                            cy: fTop + sH * 0.49,
                            scaleX: sx,
                            scaleY: sy,
                        };
                        elBarGeo = {
                            x: stageGeo.right + 10,
                            y: fTop,
                            w: elBarW,
                            h: sH,
                        };

                        drawRoundRect(ctx, stageGeo.left, fTop, orbitW, sH, 8);
                        ctx.fillStyle = "#070e18";
                        ctx.fill();
                        ctx.strokeStyle = "#22364d";
                        ctx.lineWidth = 1;
                        ctx.stroke();

                        for (const rr of [1.6, 2.9, 5.4]) {
                            ctx.beginPath();
                            ctx.ellipse(stageGeo.cx, stageGeo.cy, rr * stageGeo.scaleX, rr * stageGeo.scaleY, 0, 0, Math.PI * 2);
                            ctx.strokeStyle = rr === 2.9 ? "rgba(88,180,255,0.45)" : "rgba(120,150,185,0.25)";
                            ctx.lineWidth = rr === 2.9 ? 1.4 : 1;
                            ctx.stroke();
                        }

                        // Vibrant subject silhouette
                        ctx.fillStyle = "#2e4b6a";
                        ctx.strokeStyle = "#90c6f8";
                        ctx.lineWidth = 1.6;
                        drawRoundRect(ctx, stageGeo.cx - 10, stageGeo.cy - 17, 20, 20, 6);
                        ctx.fill();
                        ctx.stroke();
                        ctx.beginPath();
                        ctx.arc(stageGeo.cx, stageGeo.cy - 24, 7, 0, Math.PI * 2);
                        ctx.fill();
                        ctx.stroke();
                        ctx.fillStyle = "#66e0f5";
                        ctx.beginPath();
                        ctx.arc(stageGeo.cx, stageGeo.cy - 21.5, 2.2, 0, Math.PI * 2);
                        ctx.fill();

                        const rad = (az * Math.PI) / 180;
                        const wx = Math.sin(rad) * dist;
                        const wz = Math.cos(rad) * dist;
                        const persp = 1 + (wz / 10) * 0.22;
                        const cxp = stageGeo.cx + wx * stageGeo.scaleX * persp;
                        const cyp = stageGeo.cy + wz * stageGeo.scaleY * persp;

                        const ang = Math.atan2(stageGeo.cy - cyp, stageGeo.cx - cxp);
                        const len = Math.min(110, Math.hypot(stageGeo.cx - cxp, stageGeo.cy - cyp) * 0.92);
                        ctx.beginPath();
                        ctx.moveTo(cxp, cyp);
                        ctx.lineTo(cxp + Math.cos(ang - 0.34) * len, cyp + Math.sin(ang - 0.34) * len);
                        ctx.lineTo(cxp + Math.cos(ang + 0.34) * len, cyp + Math.sin(ang + 0.34) * len);
                        ctx.closePath();
                        ctx.fillStyle = dLock ? "rgba(250,204,21,0.22)" : "rgba(88,180,255,0.22)";
                        ctx.fill();

                        ctx.beginPath();
                        ctx.arc(cxp, cyp, 13, 0, Math.PI * 2);
                        ctx.fillStyle = dLock ? "#d49b00" : "#1d7bd6";
                        ctx.fill();
                        ctx.strokeStyle = "#ffffff";
                        ctx.lineWidth = 2.2;
                        ctx.stroke();
                        ctx.fillStyle = "#ffffff";
                        ctx.font = "bold 12px sans-serif";
                        ctx.textAlign = "center";
                        ctx.textBaseline = "middle";
                        ctx.fillText("C", cxp, cyp + 0.5);

                        // Vertical Camera Height Drag Bar (-45 to +60 deg)
                        drawRoundRect(ctx, elBarGeo.x, elBarGeo.y, elBarGeo.w, elBarGeo.h, 8);
                        ctx.fillStyle = "#070e18";
                        ctx.fill();
                        ctx.strokeStyle = "#2b4766";
                        ctx.stroke();
                        const trackX = elBarGeo.x + elBarGeo.w / 2;
                        const trackT = elBarGeo.y + 24;
                        const trackB = elBarGeo.y + elBarGeo.h - 24;
                        ctx.strokeStyle = "#3a5574";
                        ctx.lineWidth = 4;
                        ctx.beginPath();
                        ctx.moveTo(trackX, trackT);
                        ctx.lineTo(trackX, trackB);
                        ctx.stroke();
                        const elFrac = (Math.max(-45, Math.min(60, el)) + 45) / 105;
                        const knobY = trackB - elFrac * (trackB - trackT);
                        ctx.beginPath();
                        ctx.arc(trackX, knobY, 10, 0, Math.PI * 2);
                        ctx.fillStyle = "#38bdf8";
                        ctx.fill();
                        ctx.strokeStyle = "#fff";
                        ctx.lineWidth = 2;
                        ctx.stroke();
                        ctx.textAlign = "center";
                        ctx.font = "bold 9.5px sans-serif";
                        ctx.fillStyle = "#9ec5ea";
                        ctx.fillText(isKo ? "위+" : "High", trackX, elBarGeo.y + 12);
                        ctx.fillText(isKo ? "아래-" : "Low", trackX, elBarGeo.y + elBarGeo.h - 11);

                        // Camera Presets Row
                        let tx = lx + 10;
                        const ty1 = pY + pH - 80;
                        const cPresets = isKo
                            ? [
                                { l: "정면", az: 0, el: 0, d: 2.9 },
                                { l: "왼쪽 아래", az: -38, el: -24, d: 2.8 },
                                { l: "오른쪽 위", az: 42, el: 32, d: 2.9 },
                                { l: "뒤", az: 165, el: 8, d: 2.8 },
                                { l: "가까이", az: 0, el: 0, d: 1.4 },
                                { l: "멀리", az: 0, el: 4, d: 4.2 },
                            ]
                            : [
                                { l: "Front", az: 0, el: 0, d: 2.9 },
                                { l: "Low-L", az: -38, el: -24, d: 2.8 },
                                { l: "High-R", az: 42, el: 32, d: 2.9 },
                                { l: "Rear", az: 165, el: 8, d: 2.8 },
                                { l: "Close", az: 0, el: 0, d: 1.4 },
                                { l: "Wide", az: 0, el: 4, d: 4.2 },
                            ];
                        const cpW = (pW - 20 - 6 * (cPresets.length - 1)) / cPresets.length;
                        for (const p of cPresets) {
                            const on = active && camActive && Math.abs(wrap180(az - p.az)) < 12 && Math.abs(el - p.el) < 10 && Math.abs(dist - p.d) < 0.35;
                            tx = drawPill(tx, ty1, cpW, 23, p.l, on, "#1d7bd6", "#66b2ff", () => {
                                enW.value = true;
                                camActive = true;
                                azW.value = p.az;
                                elW.value = p.el;
                                dW.value = p.d;
                                syncJson();
                            });
                        }

                        // Gaze Row (to_agy_16: Auto | At Camera | Look Away)
                        const ty2 = pY + pH - 53;
                        const gazeLblW = 46;
                        ctx.textAlign = "left";
                        ctx.textBaseline = "middle";
                        ctx.font = "bold 11.5px sans-serif";
                        ctx.fillStyle = "#b8d2ea";
                        ctx.fillText(isKo ? "시선:" : "Gaze:", lx + 12, ty2 + 12);
                        let gx = lx + 10 + gazeLblW;
                        const gOpts = isKo
                            ? [
                                { k: "auto", l: "자동" },
                                { k: "camera", l: "카메라 보기" },
                                { k: "away", l: "다른 곳 보기" },
                            ]
                            : [
                                { k: "auto", l: "Auto" },
                                { k: "camera", l: "At Camera" },
                                { k: "away", l: "Look Away" },
                            ];
                        const gW = (pW - 20 - gazeLblW - 6 * (gOpts.length - 1)) / gOpts.length;
                        for (const go of gOpts) {
                            const gOn = go.k === "auto" ? gazeMode === "auto" : active && gazeMode === go.k;
                            const gBg = go.k === "auto" ? "#2e4157" : "#1d7bd6";
                            const gBd = go.k === "auto" ? "#6c8bab" : "#66b2ff";
                            gx = drawPill(gx, ty2, gW, 23, go.l, gOn, gBg, gBd, () => {
                                if (go.k === "auto") {
                                    gazeMode = "auto";
                                } else {
                                    enW.value = true;
                                    gazeMode = go.k;
                                }
                                syncJson();
                            });
                        }

                        // Pose Lock Row (9B-only, mutually excluded with R-1..R-3)
                        const ty3 = pY + pH - 26;
                        const lockBlocked = is4b || refsActive;
                        const lockLabel = lockBlocked
                            ? (is4b
                                ? (isKo ? "구도 고정 (9B 전용)" : "Pose Lock (9B Only)")
                                : (isKo ? "구도 고정 (참조 R-1~R-3와 동시 사용 불가)" : "Pose Lock (Disabled with R-1..R-3)"))
                            : (dLock
                                ? (isKo ? "● 구도 고정 켜짐 (인물용 · 실험 기능)" : "● Pose Lock ON (Portrait · Exp)")
                                : (isKo ? "구도 고정 (인물용 · 실험 기능)" : "Pose Lock (Portrait · Exp)"));
                        drawPill(lx + 10, ty3, pW - 20, 22, lockLabel, dLock && !lockBlocked, "#b57600", "#ffd666", () => {
                            if (dlW) {
                                dlW.value = !Boolean(dlW.value);
                                if (dlW.value) {
                                    enW.value = true;
                                    camActive = true;
                                }
                                syncJson();
                            }
                        }, lockBlocked);

                        // ---- Right Panel: Glowing 3D Key Light Sphere ----
                        drawRoundRect(ctx, rx, pY, pW, pH, 10);
                        ctx.fillStyle = "#0b1420";
                        ctx.fill();
                        ctx.strokeStyle = active && lightActive ? "#fbbf24" : "#5a4d2c";
                        ctx.lineWidth = 1.6;
                        ctx.stroke();

                        ctx.textAlign = "left";
                        ctx.font = "bold 12.5px sans-serif";
                        ctx.fillStyle = "#f5efe0";
                        ctx.fillText(isKo ? "조명 구체 (정면 0° ~ 역광 ±180°)" : "Key Light Sphere (0° front to ±180° back)", rx + 12, pY + 18);
                        ctx.textAlign = "right";
                        ctx.font = "bold 12px sans-serif";
                        ctx.fillStyle = "#ffd666";
                        ctx.fillText(`Az ${Math.round(laz)}° · El ${Math.round(lel)}°`, rx + pW - 12, pY + 18);

                        const spBot = pY + pH - 58;
                        const spR = Math.min(92, (spBot - fTop) * 0.46);
                        const scx = rx + pW * 0.5;
                        const scy = (fTop + spBot) * 0.5;
                        sphereGeo = { cx: scx, cy: scy, r: spR };
                        const lazR = (laz * Math.PI) / 180;
                        const lelR = (lel * Math.PI) / 180;
                        const isBack = Math.abs(wrap180(laz)) >= 110;
                        const vx = Math.cos(lelR) * Math.sin(lazR);
                        const vy = -Math.sin(lelR);
                        const hx = scx + vx * spR * 0.55;
                        const hy = scy + vy * spR * 0.55;
                        const gr = ctx.createRadialGradient(hx, hy, spR * 0.08, scx, scy, spR);
                        if (isBack) {
                            gr.addColorStop(0, "#1c2430");
                            gr.addColorStop(0.76, "#2c3442");
                            gr.addColorStop(1, "#ffe066");
                        } else {
                            gr.addColorStop(0, "#fff5cc");
                            gr.addColorStop(0.55, "#b38312");
                            gr.addColorStop(1, "#111827");
                        }
                        ctx.beginPath();
                        ctx.arc(scx, scy, spR, 0, Math.PI * 2);
                        ctx.fillStyle = gr;
                        ctx.fill();
                        ctx.strokeStyle = isBack ? "#ffd666" : "rgba(255,235,170,0.4)";
                        ctx.lineWidth = isBack ? 3 : 1.5;
                        ctx.stroke();

                        // Sun handle indicator
                        const ox = scx + vx * spR * 0.94;
                        const oy = scy + vy * spR * 0.94;
                        ctx.beginPath();
                        ctx.arc(ox, oy, 11, 0, Math.PI * 2);
                        ctx.fillStyle = isBack ? "#ff9f1c" : "#ffd666";
                        ctx.fill();
                        ctx.strokeStyle = "#ffffff";
                        ctx.lineWidth = 2.2;
                        ctx.stroke();

                        // Light presets row (Front 0°, Left -70°, Right +70°, Backlight 155°)
                        let ltx = rx + 10;
                        const lPresets = isKo
                            ? [
                                { l: "정면 (0°)", az: 0, el: 28 },
                                { l: "왼쪽 (-70°)", az: -70, el: 30 },
                                { l: "오른쪽 (+70°)", az: 70, el: 30 },
                                { l: "역광 (155°)", az: 155, el: 22 },
                            ]
                            : [
                                { l: "Front (0°)", az: 0, el: 28 },
                                { l: "Left (-70°)", az: -70, el: 30 },
                                { l: "Right (+70°)", az: 70, el: 30 },
                                { l: "Backlight", az: 155, el: 22 },
                            ];
                        const lpW = (pW - 20 - 6 * (lPresets.length - 1)) / lPresets.length;
                        for (const lp of lPresets) {
                            const on = active && lightActive && Math.abs(wrap180(laz - lp.az)) < 15;
                            ltx = drawPill(ltx, ty2, lpW, 24, lp.l, on, "#c78306", "#ffd666", () => {
                                enW.value = true;
                                lightActive = true;
                                if (lazW) lazW.value = lp.az;
                                if (lelW) lelW.value = lp.el;
                                syncJson();
                            });
                        }

                        // Explanatory mini note below light presets
                        ctx.textAlign = "left";
                        ctx.textBaseline = "middle";
                        ctx.font = "10.5px sans-serif";
                        ctx.fillStyle = "#9cb0c8";
                        ctx.fillText(
                            isKo
                                ? "카메라·시선·조명을 따로 켜면 해당 문구만 붙습니다."
                                : "Camera, gaze, and light cues attach independently.",
                            rx + 12,
                            ty3 + 11,
                            pW - 24
                        );

                        // ---- Live Compiled English Cue Strip ----
                        const by = pY + pH + 5;
                        const bw = effW - padX * 2;
                        drawRoundRect(ctx, lx, by, bw, cueBarH, 6);
                        ctx.fillStyle = "#08101a";
                        ctx.fill();
                        ctx.strokeStyle = active ? "rgba(88,180,255,0.55)" : "#2f4359";
                        ctx.lineWidth = 1.2;
                        ctx.stroke();

                        const cue = compilePreviewCue();
                        ctx.textAlign = "left";
                        ctx.textBaseline = "middle";
                        ctx.font = "11.5px sans-serif";
                        ctx.fillStyle = active && cue ? "#e2f2ff" : "#8fa3ba";
                        const barText = !active
                            ? (isKo ? "꺼짐 — 프롬프트를 한 글자도 바꾸지 않습니다. (무대나 구체를 드래그하면 켜집니다)" : "OFF — prompt is unchanged. (Drag camera or light sphere to enable)")
                            : (cue
                                ? (isKo ? `추가 문구 (뒤에 결합): ${cue}` : `Appended cue: ${cue}`)
                                : (isKo ? "켜짐 — 카메라나 조명을 움직여 보세요." : "ON — move camera or light to append cues."));
                        ctx.fillText(barText, lx + 12, by + cueBarH / 2 + 0.5, bw - 24);

                        ctx.restore();
                    },
                    mouse(event, pos, nd) {
                        const [px, py] = pos;
                        if (event.type === "pointerdown" || event.type === "mousedown") {
                            for (const p of pills) {
                                if (px >= p.x && px <= p.x + p.w && py >= p.y && py <= p.y + p.h) {
                                    p.cb();
                                    nd.setDirtyCanvas?.(true, true);
                                    return true;
                                }
                            }
                            if (elBarGeo && px >= elBarGeo.x && px <= elBarGeo.x + elBarGeo.w && py >= elBarGeo.y && py <= elBarGeo.y + elBarGeo.h) {
                                dragMode = "cam_el";
                                const trackT = elBarGeo.y + 24;
                                const trackB = elBarGeo.y + elBarGeo.h - 24;
                                const frac = Math.max(0, Math.min(1, (trackB - py) / Math.max(1, trackB - trackT)));
                                elW.value = Math.round(-45 + frac * 105);
                                enW.value = true;
                                camActive = true;
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                            if (stageGeo && px >= stageGeo.left && px <= stageGeo.right && py >= stageGeo.top && py <= stageGeo.bot) {
                                dragMode = "cam";
                                const wz = (py - stageGeo.cy) / stageGeo.scaleY;
                                const persp = Math.max(0.65, 1 + (wz / 10) * 0.22);
                                const wx = (px - stageGeo.cx) / (stageGeo.scaleX * persp);
                                azW.value = Math.round(wrap180((Math.atan2(wx, wz) * 180) / Math.PI));
                                dW.value = Math.round(Math.min(6.0, Math.max(1.2, Math.hypot(wx, wz))) * 20) / 20;
                                enW.value = true;
                                camActive = true;
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                            if (sphereGeo && Math.hypot(px - sphereGeo.cx, py - sphereGeo.cy) <= sphereGeo.r + 16 && lazW && lelW) {
                                dragMode = "light";
                                const nx = Math.max(-1, Math.min(1, (px - sphereGeo.cx) / sphereGeo.r));
                                const ny = Math.max(-1, Math.min(1, (py - sphereGeo.cy) / sphereGeo.r));
                                // Full -180..+180 azimuth range so backlight is directly reachable by drag!
                                lazW.value = Math.round(nx * 180);
                                lelW.value = Math.round(Math.max(-30, Math.min(85, Math.asin(-ny) * (180 / Math.PI))));
                                enW.value = true;
                                lightActive = true;
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                            return false;
                        }
                        if (event.type === "pointermove" && dragMode) {
                            if (dragMode === "cam_el" && elBarGeo) {
                                const trackT = elBarGeo.y + 24;
                                const trackB = elBarGeo.y + elBarGeo.h - 24;
                                const frac = Math.max(0, Math.min(1, (trackB - py) / Math.max(1, trackB - trackT)));
                                elW.value = Math.round(-45 + frac * 105);
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                            if (dragMode === "cam" && stageGeo) {
                                const wz = (py - stageGeo.cy) / stageGeo.scaleY;
                                const persp = Math.max(0.65, 1 + (wz / 10) * 0.22);
                                const wx = (px - stageGeo.cx) / (stageGeo.scaleX * persp);
                                azW.value = Math.round(wrap180((Math.atan2(wx, wz) * 180) / Math.PI));
                                dW.value = Math.round(Math.min(6.0, Math.max(1.2, Math.hypot(wx, wz))) * 20) / 20;
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                            if (dragMode === "light" && sphereGeo && lazW && lelW) {
                                const nx = Math.max(-1, Math.min(1, (px - sphereGeo.cx) / sphereGeo.r));
                                const ny = Math.max(-1, Math.min(1, (py - sphereGeo.cy) / sphereGeo.r));
                                lazW.value = Math.round(nx * 180);
                                lelW.value = Math.round(Math.max(-30, Math.min(85, Math.asin(-ny) * (180 / Math.PI))));
                                syncJson();
                                nd.setDirtyCanvas?.(true, true);
                                return true;
                            }
                        }
                        if (event.type === "pointerup" || event.type === "mouseup") {
                            if (dragMode) {
                                dragMode = null;
                                return true;
                            }
                        }
                        return false;
                    },
                };

                node.widgets.unshift(stageWidget);
                const origCfg = node.onConfigure;
                node.onConfigure = function () {
                    const r = origCfg ? origCfg.apply(this, arguments) : undefined;
                    loadStateFromJson();
                    syncJson();
                    applyListsVis(false);
                    return r;
                };
                loadStateFromJson();
                syncJson();
                applyListsVis(false);
                return res;
            };
        }
    },
});
