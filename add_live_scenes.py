"""Inject 9 Live Pixel-Art Wallpaper scenes from Theme-Opencode-Tzy into cosmicTheme.js."""
import os

p = r"C:\Users\mifta\.gemini\antigravity\cosmic-theme\cosmicTheme.js"
t = open(p, encoding="utf-8").read()

# 1. Add storage key & state
if "STORAGE_KEY_SCENE" not in t:
    t = t.replace(
        'const STORAGE_KEY_OPTS = "agy_cosmic_theme_opts";',
        'const STORAGE_KEY_OPTS = "agy_cosmic_theme_opts";\nconst STORAGE_KEY_SCENE = "agy_cosmic_live_scene";',
        1,
    )

if "let currentScene =" not in t:
    t = t.replace(
        'let currentPreset = "cosmic-violet";',
        'let currentPreset = "cosmic-violet";\n    let currentScene = "none";',
        1,
    )
    t = t.replace(
        "        const savedOpts = g.localStorage?.getItem(STORAGE_KEY_OPTS);",
        '        const savedScene = g.localStorage?.getItem(STORAGE_KEY_SCENE);\n        if (savedScene) currentScene = savedScene;\n        const savedOpts = g.localStorage?.getItem(STORAGE_KEY_OPTS);',
        1,
    )

# 2. Add CSS for pixel wallpaper canvas & scene select
css_add = """
#agy-live-scene {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    image-rendering: pixelated;
    opacity: 0.42;
}
.agy-tp-scene-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    border-top: 1px solid var(--border);
    padding-top: 8px;
    margin-bottom: 8px;
    font-size: 11px;
}
.agy-tp-select {
    background: rgba(255,255,255,0.08);
    color: var(--foreground);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 3px 6px;
    font-size: 11px;
    outline: none;
    cursor: pointer;
}
.agy-tp-select option {
    background: #120c24;
    color: #f2ecff;
}
"""
if "#agy-live-scene" not in t:
    t = t.replace(".agy-tp-test:hover { background: rgba(255,255,255,0.12); }", ".agy-tp-test:hover { background: rgba(255,255,255,0.12); }\n" + css_add, 1)

# 3. Add liveCanvasEl inside createChatAtmosphere
if "let liveCanvasEl = null;" not in t:
    t = t.replace(
        "    let canvasEl = null;",
        "    let canvasEl = null;\n    let liveCanvasEl = null;",
        1,
    )
    t = t.replace(
        '        canvasEl = doc.createElement("canvas");',
        '        liveCanvasEl = doc.createElement("canvas");\n        liveCanvasEl.id = "agy-live-scene";\n        liveCanvasEl.width = 160;\n        liveCanvasEl.height = 100;\n        atmo.appendChild(liveCanvasEl);\n        canvasEl = doc.createElement("canvas");',
        1,
    )

# 4. Add scene renderer in tick()
scene_fn = """
    function renderLiveScene(now) {
        if (!liveCanvasEl) return;
        if (currentScene === "none") {
            liveCanvasEl.style.display = "none";
            return;
        }
        liveCanvasEl.style.display = "block";
        const ctx = liveCanvasEl.getContext("2d");
        if (!ctx) return;
        const w = 160, h = 100;
        const t = now * 0.001;
        ctx.clearRect(0, 0, w, h);

        if (currentScene === "moonlit") {
            ctx.fillStyle = "#0b0820"; ctx.fillRect(0, 0, w, h);
            ctx.fillStyle = "#fde68a"; ctx.beginPath(); ctx.arc(126, 22, 10, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "#0b0820"; ctx.beginPath(); ctx.arc(130, 19, 9, 0, Math.PI * 2); ctx.fill();
            for (let i = 0; i < 24; i++) {
                ctx.fillStyle = `rgba(255,255,255,${0.3 + 0.6 * Math.abs(Math.sin(t + i))})`;
                ctx.fillRect((i * 37) % w, (i * 23) % 65, 1, 1);
            }
            ctx.fillStyle = "rgba(167,139,250,0.22)";
            for (let i = 0; i < 4; i++) ctx.fillRect(((t * 6 + i * 45) % (w + 40)) - 40, 26 + i * 9, 34, 4);
        } else if (currentScene === "neonrain") {
            ctx.fillStyle = "#070412"; ctx.fillRect(0, 0, w, h);
            const cols = ["#a855f7", "#38bdf8", "#f43f5e", "#e879f9"];
            for (let i = 0; i < 36; i++) {
                ctx.fillStyle = cols[i % cols.length];
                const x = (i * 19) % w;
                const y = ((t * (35 + (i % 4) * 12) + i * 17) % (h + 12)) - 12;
                ctx.fillRect(x, y, 1, 7);
            }
        } else if (currentScene === "koipond") {
            ctx.fillStyle = "#051923"; ctx.fillRect(0, 0, w, h);
            ctx.fillStyle = "#14532d";
            ctx.fillRect(20, 20, 14, 10); ctx.fillRect(118, 65, 16, 11);
            for (let i = 0; i < 3; i++) {
                const kx = ((t * 14 + i * 55) % (w + 20)) - 10;
                const ky = 28 + i * 24 + Math.sin(t * 2 + i) * 5;
                ctx.fillStyle = i % 2 === 0 ? "#fb923c" : "#f8fafc";
                ctx.fillRect(kx, ky, 7, 3);
                ctx.fillStyle = "#ef4444"; ctx.fillRect(kx + 4, ky, 2, 3);
            }
        } else if (currentScene === "fireflies") {
            ctx.fillStyle = "#06120e"; ctx.fillRect(0, 0, w, h);
            for (let i = 0; i < 20; i++) {
                const fx = (Math.sin(t * 0.6 + i * 1.7) * 0.4 + 0.5) * w;
                const fy = (Math.cos(t * 0.5 + i * 2.1) * 0.4 + 0.5) * h;
                const a = 0.25 + 0.75 * Math.abs(Math.sin(t * 2.2 + i));
                ctx.fillStyle = `rgba(190,242,100,${a.toFixed(2)})`;
                ctx.fillRect(fx, fy, 2, 2);
            }
        } else if (currentScene === "clawd") {
            ctx.fillStyle = "#090612"; ctx.fillRect(0, 0, w, h);
            const bob = Math.sin(t * 2) * 3;
            ctx.fillStyle = "#e11d48"; ctx.fillRect(72, 46 + bob, 16, 10);
            ctx.fillStyle = "#fef08a"; ctx.fillRect(75, 49 + bob, 2, 2); ctx.fillRect(83, 49 + bob, 2, 2);
            for (let i = 0; i < 12; i++) {
                ctx.fillStyle = "rgba(192,132,252,0.45)";
                ctx.fillRect((i * 29) % w, h - ((t * 14 + i * 19) % h), 2, 2);
            }
        } else if (currentScene === "honulagoon") {
            ctx.fillStyle = "#042f2e"; ctx.fillRect(0, 0, w, h);
            const tx = ((t * 10) % (w + 20)) - 10;
            const ty = 48 + Math.sin(t * 1.6) * 4;
            ctx.fillStyle = "#34d399"; ctx.fillRect(tx, ty, 10, 6);
            ctx.fillStyle = "#059669"; ctx.fillRect(tx + 2, ty + 1, 6, 4);
        } else if (currentScene === "lanternnight") {
            ctx.fillStyle = "#120718"; ctx.fillRect(0, 0, w, h);
            for (let i = 0; i < 10; i++) {
                const lx = (i * 23 + 12) % (w - 10) + Math.sin(t + i) * 3;
                const ly = h - ((t * 8 + i * 15) % (h + 15));
                ctx.fillStyle = "#fb923c"; ctx.fillRect(lx, ly, 5, 7);
                ctx.fillStyle = "#fef08a"; ctx.fillRect(lx + 1, ly + 2, 3, 3);
            }
        } else if (currentScene === "jellyfish") {
            ctx.fillStyle = "#050a1f"; ctx.fillRect(0, 0, w, h);
            for (let i = 0; i < 4; i++) {
                const jx = 24 + i * 36 + Math.sin(t + i) * 4;
                const jy = 30 + (i % 2) * 26 + Math.cos(t * 1.5 + i) * 6;
                ctx.fillStyle = "rgba(192,132,252,0.75)"; ctx.fillRect(jx, jy, 10, 6);
                ctx.fillStyle = "rgba(244,114,182,0.5)";
                ctx.fillRect(jx + 2, jy + 6, 1, 7); ctx.fillRect(jx + 7, jy + 6, 1, 7);
            }
        } else if (currentScene === "clouddrift") {
            ctx.fillStyle = "#1e1b4b"; ctx.fillRect(0, 0, w, h);
            ctx.fillStyle = "rgba(251,146,60,0.22)"; ctx.fillRect(0, 65, w, 35);
            ctx.fillStyle = "rgba(248,250,252,0.35)";
            for (let i = 0; i < 6; i++) {
                const cx = ((t * (5 + (i % 3) * 2) + i * 33) % (w + 40)) - 40;
                ctx.fillRect(cx, 16 + i * 12, 28, 7);
            }
        }
    }
"""
if "function renderLiveScene(" not in t:
    t = t.replace("    function drawFourPointStar(", scene_fn + "\n    function drawFourPointStar(", 1)
    t = t.replace(
        "        // Cosmic canvas (sparkles + meteor shower)",
        "        renderLiveScene(now);\n        // Cosmic canvas (sparkles + meteor shower)",
        1,
    )

# 5. Add scene selector to Theme Studio Panel
scene_ui = """<div class="agy-tp-scene-row">
  <span>Live Wallpaper</span>
  <select class="agy-tp-select" id="agy-scene-select">
    <option value="none">Cosmic Default</option>
    <option value="moonlit">Moonlit</option>
    <option value="neonrain">Neon Rain</option>
    <option value="koipond">Koi Pond</option>
    <option value="fireflies">Fireflies</option>
    <option value="clawd">Clawd</option>
    <option value="honulagoon">Honu Lagoon</option>
    <option value="lanternnight">Lantern Night</option>
    <option value="jellyfish">Jellyfish</option>
    <option value="clouddrift">Cloud Drift</option>
  </select>
</div>"""

if "agy-scene-select" not in t:
    t = t.replace(
        '<button type="button" class="agy-tp-test">',
        scene_ui + '\n<button type="button" class="agy-tp-test">',
        1,
    )
    t = t.replace(
        '        panel.querySelector(".agy-tp-test")',
        '        const sel = panel.querySelector("#agy-scene-select");\n        if (sel) {\n            sel.value = currentScene;\n            sel.addEventListener("change", () => {\n                currentScene = sel.value;\n                try { g.localStorage?.setItem(STORAGE_KEY_SCENE, currentScene); } catch { }\n            });\n        }\n        panel.querySelector(".agy-tp-test")',
        1,
    )

open(p, "w", encoding="utf-8").write(t)
print("Updated cosmicTheme.js with 9 Live Scenes!")
