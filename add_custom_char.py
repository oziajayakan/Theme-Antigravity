"""Add custom character upload & validation to cosmicTheme.js."""
p = r"C:\Users\mifta\.gemini\antigravity\cosmic-theme\cosmicTheme.js"
t = open(p, encoding="utf-8").read()

if "STORAGE_KEY_CUSTOM_CHAR" not in t:
    t = t.replace(
        'const STORAGE_KEY_SCENE = "agy_cosmic_live_scene";',
        'const STORAGE_KEY_SCENE = "agy_cosmic_live_scene";\nconst STORAGE_KEY_CUSTOM_CHAR = "agy_cosmic_custom_char";',
        1,
    )

if "let customCharData =" not in t:
    t = t.replace(
        'let currentScene = "none";',
        'let currentScene = "none";\n    let customCharData = null;',
        1,
    )
    t = t.replace(
        "        const savedScene = g.localStorage?.getItem(STORAGE_KEY_SCENE);",
        "        const savedChar = g.localStorage?.getItem(STORAGE_KEY_CUSTOM_CHAR);\n        if (savedChar && savedChar.startsWith('data:image/')) customCharData = savedChar;\n        const savedScene = g.localStorage?.getItem(STORAGE_KEY_SCENE);",
        1,
    )

# Helper to render either custom character or layered Fern
old_fn = '        wrap.innerHTML ='
if "agy-custom-char-img" not in t and old_fn in t:
    t = t.replace(
        "function createAnimeCharacter() {\n        const wrap = doc.createElement(\"div\");\n        wrap.id = \"agy-anime-char\";",
        """function renderCharacterContent(wrap) {
        if (customCharData) {
            wrap.innerHTML = '<img class="agy-custom-char-img" src="' + customCharData + '" alt="Custom Character" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;"/>';
            wrap.style.aspectRatio = String(FERN_META.aspect);
            return;
        }
        const img = (cls, k) => '<img class="' + cls + '" src="data:image/png;base64,' + FERN_LAYERS[k] + '"/>';
        const lids = FERN_META.eyes.map((e) =>
            '<i class="fern-lid" style="left:' + (e[0] * 100).toFixed(2) + '%;top:' + (e[1] * 100).toFixed(2) + '%;background:' + FERN_META.skin + '"></i>').join("");
        const petals = [0, 1, 2].map((i) => '<b class="fern-leaf l' + i + '"></b>').join("");
        wrap.innerHTML =
            img("fern-body", "body") + img("fern-hair fern-hair-l", "hairL") + img("fern-hair fern-hair-r", "hairR") +
            '<div class="fern-head">' + img("fern-head-img", "head") + lids + '</div>' + petals;
        wrap.style.aspectRatio = String(FERN_META.aspect);
        wrap.style.setProperty("--cut", (FERN_META.cut * 100).toFixed(1) + "%");
    }
    function createAnimeCharacter() {
        const wrap = doc.createElement("div");
        wrap.id = "agy-anime-char";
        renderCharacterContent(wrap);
        return wrap;
    }
    function _unusedCreateAnimeCharacter() {
        const wrap = doc.createElement("div");""",
        1,
    )

# Add CSS for custom char controls
char_css = """
.agy-tp-char-row {
    display: flex;
    gap: 5px;
    margin-bottom: 6px;
}
.agy-tp-mini-btn {
    flex: 1;
    padding: 5px 6px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.06);
    color: var(--foreground);
    font-size: 10px;
    font-weight: 600;
    cursor: pointer;
    text-align: center;
}
.agy-tp-mini-btn:hover { background: rgba(255,255,255,0.12); }
.agy-tp-hint {
    font-size: 9.5px;
    opacity: 0.72;
    margin-bottom: 8px;
    line-height: 1.3;
}
"""
if ".agy-tp-char-row" not in t:
    t = t.replace("#agy-live-scene {", char_css + "\n#agy-live-scene {", 1)

# Add UI controls in panel
char_ui = """<div class="agy-tp-char-row">
  <button type="button" class="agy-tp-mini-btn" id="agy-char-upload-btn">📁 Custom Karakter</button>
  <button type="button" class="agy-tp-mini-btn" id="agy-char-reset-btn">↺ Reset Fern</button>
  <input type="file" id="agy-char-file" accept="image/png,image/webp,image/gif" style="display:none"/>
</div>
<div class="agy-tp-hint" id="agy-char-hint">Syarat: PNG/WebP/GIF, maks 1.5 MB (disarankan transparan).</div>"""

if "agy-char-upload-btn" not in t:
    t = t.replace(
        '<div class="agy-tp-scene-row">',
        char_ui + '\n<div class="agy-tp-scene-row">',
        1,
    )
    handler = """        const uploadBtn = panel.querySelector("#agy-char-upload-btn");
        const resetBtn = panel.querySelector("#agy-char-reset-btn");
        const fileInp = panel.querySelector("#agy-char-file");
        const hintEl = panel.querySelector("#agy-char-hint");
        if (uploadBtn && fileInp) {
            uploadBtn.addEventListener("click", () => fileInp.click());
            fileInp.addEventListener("change", () => {
                const f = fileInp.files && fileInp.files[0];
                if (!f) return;
                const okType = ["image/png", "image/webp", "image/gif"].includes(f.type);
                if (!okType) {
                    if (hintEl) hintEl.textContent = "❌ Format wajib PNG, WebP, atau GIF.";
                    return;
                }
                if (f.size > 1536 * 1024) {
                    if (hintEl) hintEl.textContent = "❌ Ukuran maks 1.5 MB.";
                    return;
                }
                const reader = new g.FileReader();
                reader.onload = () => {
                    customCharData = String(reader.result || "");
                    try { g.localStorage?.setItem(STORAGE_KEY_CUSTOM_CHAR, customCharData); } catch {
                        if (hintEl) hintEl.textContent = "⚠️ File terlalu besar untuk disimpan permanen.";
                    }
                    const ch = doc.getElementById("agy-anime-char");
                    if (ch) renderCharacterContent(ch);
                    if (hintEl) hintEl.textContent = "✅ Karakter custom diterapkan!";
                };
                reader.readAsDataURL(f);
            });
        }
        if (resetBtn) {
            resetBtn.addEventListener("click", () => {
                customCharData = null;
                try { g.localStorage?.removeItem(STORAGE_KEY_CUSTOM_CHAR); } catch { }
                const ch = doc.getElementById("agy-anime-char");
                if (ch) renderCharacterContent(ch);
                if (hintEl) hintEl.textContent = "↺ Kembali ke karakter Fern.";
            });
        }
        const sel = panel.querySelector("#agy-scene-select");"""
    t = t.replace('        const sel = panel.querySelector("#agy-scene-select");', handler, 1)

open(p, "w", encoding="utf-8").write(t)
print("Added custom character feature!")
