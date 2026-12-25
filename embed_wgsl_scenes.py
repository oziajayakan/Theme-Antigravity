"""Embed the exact, unmodified WGSL scenes from Theme-Opencode-Tzy into cosmicTheme.js
with a lightweight WebGPU shader runner (keeps custom character separate).
"""
import glob, json, os, re

SCENES_DIR = r"C:\Users\mifta\.gemini\antigravity\scratch\Theme-Opencode-Tzy\scenes"
THEME_JS = r"C:\Users\mifta\.gemini\antigravity\cosmic-theme\cosmicTheme.js"

wgsl_map = {}
for path in sorted(glob.glob(os.path.join(SCENES_DIR, "*.wgsl"))):
    name = os.path.splitext(os.path.basename(path))[0]
    wgsl_map[name] = open(path, encoding="utf-8").read()

print("Loaded exact WGSL scenes:", sorted(wgsl_map.keys()))

t = open(THEME_JS, encoding="utf-8").read()

# Inject WGSL_SCENES JSON constant
scenes_js = "const WGSL_SCENES = " + json.dumps(wgsl_map) + ";\n"
if "const WGSL_SCENES =" in t:
    t = re.sub(r"const WGSL_SCENES = .*?;\n", lambda m: scenes_js, t, count=1, flags=re.S)
else:
    t = t.replace('const STORAGE_KEY_SCENE = "agy_cosmic_live_scene";', scenes_js + 'const STORAGE_KEY_SCENE = "agy_cosmic_live_scene";', 1)

# Add WebGPU runner right before renderLiveScene
wgpu_code = """
    // Exact WGSL WebGPU runner for Theme-Opencode-Tzy scenes (unmodified shader source)
    const WGSL_PRELUDE = `
struct RuneShaderIn {
    @builtin(position) pos: vec4<f32>,
    @location(0) uv: vec2<f32>,
};
struct RuneUniforms {
    size: vec2<f32>,
    time: f32,
    _pad: f32,
    params: array<vec4<f32>, 3>,
};
@group(0) @binding(0) var<uniform> u_rune: RuneUniforms;
fn rune_sample_srgb(uv: vec2<f32>) -> vec4<f32> {
    return vec4<f32>(u_rune.params[0].x, u_rune.params[0].y, u_rune.params[0].z, 1.0);
}
@vertex
fn vs_main(@builtin(vertex_index) idx: u32) -> RuneShaderIn {
    var pos = array<vec2<f32>, 3>(
        vec2<f32>(-1.0, -1.0),
        vec2<f32>( 3.0, -1.0),
        vec2<f32>(-1.0,  3.0)
    );
    var out: RuneShaderIn;
    out.pos = vec4<f32>(pos[idx], 0.0, 1.0);
    out.uv = vec2<f32>((pos[idx].x + 1.0) * 0.5, (1.0 - pos[idx].y) * 0.5);
    return out;
}
`;
    let wgpuState = { ready: false, failed: false, device: null, ctx: null, format: null, ubuf: null, pipes: {}, scene: "none" };
    async function initWebGpu() {
        if (wgpuState.ready || wgpuState.failed || !liveCanvasEl) return;
        if (!g.navigator || !g.navigator.gpu) { wgpuState.failed = true; return; }
        try {
            const adapter = await g.navigator.gpu.requestAdapter();
            if (!adapter) { wgpuState.failed = true; return; }
            const device = await adapter.requestDevice();
            const ctx = liveCanvasEl.getContext("webgpu");
            if (!ctx) { wgpuState.failed = true; return; }
            const format = g.navigator.gpu.getPreferredCanvasFormat();
            ctx.configure({ device, format, alphaMode: "premultiplied" });
            const ubuf = device.createBuffer({ size: 64, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
            wgpuState = { ready: true, failed: false, device, ctx, format, ubuf, pipes: {}, scene: "none" };
        } catch {
            wgpuState.failed = true;
        }
    }
    function renderWgslFrame(now) {
        if (!wgpuState.ready || currentScene === "none" || !WGSL_SCENES[currentScene]) return false;
        const { device, ctx, format, ubuf, pipes } = wgpuState;
        if (!pipes[currentScene]) {
            try {
                const mod = device.createShaderModule({ code: WGSL_PRELUDE + "\\n" + WGSL_SCENES[currentScene] });
                const pipe = device.createRenderPipeline({
                    layout: "auto",
                    vertex: { module: mod, entryPoint: "vs_main" },
                    fragment: { module: mod, entryPoint: "fs_main", targets: [{ format }] },
                    primitive: { topology: "triangle-list" },
                });
                const bind = device.createBindGroup({
                    layout: pipe.getBindGroupLayout(0),
                    entries: [{ binding: 0, resource: { buffer: ubuf } }],
                });
                pipes[currentScene] = { pipe, bind };
            } catch {
                wgpuState.failed = true;
                return false;
            }
        }
        const { pipe, bind } = pipes[currentScene];
        const w = liveCanvasEl.width, h = liveCanvasEl.height;
        const bgHex = (PRESETS[currentPreset]?.vars?.["--background"] || "#090612").replace("#", "");
        const br = parseInt(bgHex.slice(0, 2), 16) / 255;
        const bg = parseInt(bgHex.slice(2, 4), 16) / 255;
        const bb = parseInt(bgHex.slice(4, 6), 16) / 255;
        const u = new Float32Array([
            w, h, now * 0.001, 0,
            br, bg, bb, 1.0,
            1.0, 8.0, 0.0, now * 0.001,
            0.0, 1.0, 0.0, 0.0,
        ]);
        device.queue.writeBuffer(ubuf, 0, u);
        const enc = device.createCommandEncoder();
        const pass = enc.beginRenderPass({
            colorAttachments: [{ view: ctx.getCurrentTexture().createView(), loadOp: "clear", storeOp: "store", clearValue: { r: br, g: bg, b: bb, a: 1 } }],
        });
        pass.setPipeline(pipe);
        pass.setBindGroup(0, bind);
        pass.draw(3);
        pass.end();
        device.queue.submit([enc.finish()]);
        return true;
    }
"""

if "const WGSL_PRELUDE =" not in t:
    t = t.replace("    function renderLiveScene(now) {", wgpu_code + "\n    function renderLiveScene(now) {", 1)
    t = t.replace(
        '        liveCanvasEl.style.display = "block";\n        const ctx = liveCanvasEl.getContext("2d");',
        '        liveCanvasEl.style.display = "block";\n        if (!wgpuState.ready && !wgpuState.failed) initWebGpu();\n        if (wgpuState.ready && renderWgslFrame(now)) return;\n        const ctx = liveCanvasEl.getContext("2d");',
        1,
    )

open(THEME_JS, "w", encoding="utf-8").write(t)
print("Embedded exact WGSL runner into cosmicTheme.js!")
