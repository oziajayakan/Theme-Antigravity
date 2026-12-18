import re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
p = 'cosmicTheme.js'
t = open(p, encoding='utf-8').read()
b64 = open('fern.b64').read()

new = '''function createAnimeCharacter() {
        const wrap = doc.createElement("div");
        wrap.id = "agy-anime-char";
        const src = "data:image/png;base64," + FERN_B64;
        wrap.innerHTML = '<img class="fern-top" src="' + src + '"/><img class="fern-bot" src="' + src + '"/>';
        return wrap;
    }'''
t = re.sub(r'function createAnimeCharacter\(\) \{.*?return wrap;\n    \}', lambda m: new, t, count=1, flags=re.S)

if 'const FERN_B64' not in t:
    t = t.replace('const STORAGE_KEY_PRESET', 'const FERN_B64 = "' + b64 + '";\nconst STORAGE_KEY_PRESET', 1)

css = '''#agy-anime-char {
    position: fixed;
    left: 4px;
    bottom: 40px;
    width: 124px;
    height: 250px;
    pointer-events: none;
    z-index: 9990;
    filter: drop-shadow(0 0 10px var(--agy-glow-1));
    animation: agyCharFloat 5.5s ease-in-out infinite;
}
#agy-anime-char img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
#agy-anime-char .fern-top { clip-path: inset(0 0 52% 0); }
#agy-anime-char .fern-bot { clip-path: inset(47% 0 0 0); transform-origin: 50% 47%; animation: agyHairWind 4.2s ease-in-out infinite; }
@keyframes agyHairWind {
    0%, 100% { transform: skewX(0deg) rotate(0deg); }
    35% { transform: skewX(-3.2deg) rotate(0.8deg); }
    70% { transform: skewX(2deg) rotate(-0.6deg); }
}
'''
t = re.sub(r'#agy-anime-char \{.*?\n\}\n#agy-anime-char \.wind-1.*?\n#agy-anime-char \.wind-3[^\n]*\n', lambda m: css, t, count=1, flags=re.S)
open(p, 'w', encoding='utf-8').write(t)
print('fern-bot' in t, 'agyHairWind' in t, 'FERN_B64' in t, 'wind-1 {' in t)
