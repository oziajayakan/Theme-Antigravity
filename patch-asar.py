"""Patch Antigravity app.asar: inline Cosmic theme into dist/preload.js (sandbox-safe).
Usage: python patch-asar.py [out_path]   (default: replaces app.asar in place)
"""
import json, os, shutil, struct, sys, tempfile

RES = r"C:\Users\mifta\AppData\Local\Programs\antigravity\resources"
ASAR = os.path.join(RES, "app.asar")
BAK = os.path.join(RES, "app.asar.bak")
THEME = r"C:\Users\mifta\.gemini\antigravity\cosmic-theme\cosmicTheme.js"
MARK = "__COSMIC_INLINE__"


def read_asar(path):
    with open(path, "rb") as f:
        f.read(8)
        f.read(4)
        n = struct.unpack("<I", f.read(4))[0]
        hdr = json.loads(f.read(n).decode())
    return hdr


def preload_of(path):
    hdr = read_asar(path)
    node = hdr["files"]["dist"]["files"]["preload.js"]
    with open(path, "rb") as f:
        f.seek(4)
        hs = struct.unpack("<I", f.read(4))[0]
        f.seek(8 + hs + int(node["offset"]))
        return f.read(node["size"]).decode("utf-8", "replace")


def extract(src, dst):
    with open(src, "rb") as f:
        f.read(4)
        hs = struct.unpack("<I", f.read(4))[0]
        f.read(4)
        n = struct.unpack("<I", f.read(4))[0]
        hdr = json.loads(f.read(n).decode())
        base = 8 + hs

        def walk(node, d):
            os.makedirs(d, exist_ok=True)
            for k, v in node.get("files", {}).items():
                t = os.path.join(d, k)
                if "files" in v:
                    walk(v, t)
                elif v.get("unpacked"):
                    continue
                else:
                    f.seek(base + int(v["offset"]))
                    with open(t, "wb") as o:
                        o.write(f.read(int(v["size"])))

        walk(hdr, dst)
    return hdr


def pack(work, orig_hdr, out):
    chunks, off = [], [0]

    def build(d, orig):
        files = {}
        names = sorted(os.listdir(d))
        if orig and "files" in orig:
            for k, v in orig["files"].items():
                if v.get("unpacked") and k not in names:
                    files[k] = dict(v)
        for nm in names:
            p = os.path.join(d, nm)
            oc = orig["files"].get(nm) if orig and "files" in orig else None
            if os.path.isdir(p):
                files[nm] = build(p, oc)
            else:
                data = open(p, "rb").read()
                files[nm] = {"size": len(data), "offset": str(off[0])}
                chunks.append(data)
                off[0] += len(data)
        return {"files": files}

    h = json.dumps(build(work, orig_hdr), separators=(",", ":")).encode()
    pad = (4 - len(h) % 4) % 4
    with open(out, "wb") as o:
        o.write(struct.pack("<IIII", 4, len(h) + pad + 8, len(h) + pad + 4, len(h)))
        o.write(h + b"\0" * pad)
        for c in chunks:
            o.write(c)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else ASAR
    if not os.path.exists(BAK):
        shutil.copy2(ASAR, BAK)  # first run only: keep pristine original
    # if app was updated (current asar is not ours and differs from bak), refresh bak
    if out == ASAR:
        cur = preload_of(ASAR)
        if MARK in cur:
            theme_now = open(THEME, encoding="utf-8").read()
            if theme_now in cur:
                return  # already up to date
        else:
            shutil.copy2(ASAR, BAK)  # new pristine version after app update
    work = tempfile.mkdtemp(prefix="agy_cosmic_")
    try:
        hdr = extract(BAK, work)
        pp = os.path.join(work, "dist", "preload.js")
        txt = open(pp, encoding="utf-8").read()
        theme = open(THEME, encoding="utf-8").read()
        txt += ("\n/* " + MARK + " */\n(function(){ const exports = {};\n" + theme +
                "\ntry { exports.installCosmicTheme(); } catch (e) { console.warn('[Cosmic]', e); }\n})();\n")
        open(pp, "w", encoding="utf-8").write(txt)
        tmp = out + ".tmp"
        pack(work, hdr, tmp)
        os.replace(tmp, out)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
