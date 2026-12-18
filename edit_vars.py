import os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
p = 'cosmicTheme.js'
t = open(p, encoding='utf-8').read()

old = re.search(r'    function applyPreset\(key\) \{.*?\n    \}\n', t, re.S).group(0)
new = '''    const APP_VAR_MAP = {
        "--background": "--background", "--shell": "--background", "--foreground": "--foreground",
        "--primary": "--primary", "--primary-foreground": "--primary-foreground",
        "--cta": "--primary", "--cta-foreground": "--primary-foreground",
        "--secondary": "--secondary", "--secondary-foreground": "--secondary-foreground",
        "--muted": "--muted", "--muted-foreground": "--muted-foreground",
        "--border": "--border", "--card": "--card", "--card-border": "--border",
        "--sidebar": "--sidebar-background", "--sidebar-muted": "--sidebar-background",
        "--sidebar-secondary": "--accent", "--glass": "--card", "--glass-border": "--border",
    };
    function applyPreset(key) {
        if (!PRESETS[key]) return;
        currentPreset = key;
        const root = doc.documentElement;
        root.setAttribute("data-agy-theme", key);
        const vars = PRESETS[key].vars;
        let css = "";
        for (const [k, v] of Object.entries(vars)) {
            root.style.setProperty(k, v);
            css += k + ":" + v + " !important;";
        }
        for (const [appVar, src] of Object.entries(APP_VAR_MAP)) {
            if (vars[src]) css += appVar + ":" + vars[src] + " !important;";
        }
        let st = doc.getElementById("agy-app-vars");
        if (!st) {
            st = doc.createElement("style");
            st.id = "agy-app-vars";
            (doc.head || doc.documentElement).appendChild(st);
        }
        st.textContent = ":root[data-agy-theme], :root[data-agy-theme] body, :root[data-agy-theme] .dark, :root[data-agy-theme] #root {" + css + "}";
        try {
            g.localStorage?.setItem(STORAGE_KEY_PRESET, key);
        } catch { }
        updatePanelUI();
    }
'''
t = t.replace(old, new, 1)
t = t.replace('    height: 250px;\n    width: auto;', '    height: 330px;\n    width: auto;', 1)
open(p, 'w', encoding='utf-8').write(t)
print('height330', 'height: 330px' in t, 'APP_VAR_MAP' in t)
