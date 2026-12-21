from markdown_it import MarkdownIt
"""Build the static skills site into _site/ from skills/*/SKILL.md."""
import html, os, pathlib, re, shutil, zipfile
import yaml
root = pathlib.Path(__file__).resolve().parent.parent
out = root/'_site'
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(root/'site/fonts', out/'fonts')
e = html.escape
STROKES = dict(zip('abcdefghijklmnopqrstuvwxyz0123456789', '''06 02 20 42 46/04 44|00 06 36 45 44 33 03/00 30 41 42 33|41 30 10 01 05 16 36 45|00 06 26 44 42 20 00|40 00 06 46/03 33|40 00 06/03 33|41 30 10 01 05 16 36 45 43 23|00 06/40 46/03 43|10 30/20 26/16 36|20 40/30 35 26 16 05|00 06/40 03 46|00 06 46|06 00 23 40 46|06 00 01 45 46 40|10 30 41 45 36 16 05 01 10|06 00 30 41 42 33 03|10 30 41 44 26 16 05 01 10/24 46|06 00 30 41 42 33 03/23 46|41 30 10 01 02 13 33 44 45 36 16 05|00 40/20 26|00 05 16 36 45 40|00 02 26 42 40|00 06 23 46 40|00 01 45 46/40 41 05 06|00 01 23 41 40/23 26|00 40 41 05 06 46|10 30 41 45 36 16 05 01 10|11 20 26/16 36|01 10 30 41 42 06 46|00 40 22 32 43 45 36 16 05|36 30 04 44|40 00 02 32 43 45 36 06|30 12 04 05 16 36 45 44 33 03|00 40 41 23 26|10 30 41 42 33 13 02 01 10/13 04 05 16 36 45 44 33|43 13 02 01 10 30 41 42 34 16'''.split('|')))

def letter(c, word):
    path = []
    for stroke in STROKES.get(c, STROKES['x']).split('/'):
        pts = [(int(a), int(b)) for a, b in stroke.split()]
        for (x, y), (u, v) in zip(pts, pts[1:]):
            n = max(abs(u-x), abs(v-y))
            for i in range(n+1):
                q = (round(x+(u-x)*i/n), round(y+(v-y)*i/n))
                if q not in path: path.append(q)
    word = re.sub(r'\W', '', word) or 'x'
    n = len(word)
    lit = max(range(max(1, len(path)//n)), key=lambda k: sum(x <= 2 and y >= 3 for x, y in path[k*n:(k+1)*n]))
    cells = ''.join(f'<b style="grid-area:{y+1}/{x+1}"' + (' class="lit"' if i//n == lit else '') + f'>{word[i%len(word)]}</b>' for i, (x, y) in enumerate(path))
    return f'<span class="hero" aria-hidden="true">{cells}</span>'

md = MarkdownIt('commonmark', {'html': False}).enable('table')
def render(src): return md.render(re.sub(r'\A---\n.*?\n---\n', '', src, flags=re.S))
REPO = 'https://github.com/' + os.environ.get('GITHUB_REPOSITORY', 'git-aarvin/skills')

def meta(src):
    m = re.match(r'---\n(.*?)\n---\n', src, re.S)
    block = m.group(1) if m else ''
    try:
        return yaml.safe_load(block) or {}
    except yaml.YAMLError:  # e.g. an unquoted colon in the description
        return dict(re.findall(r'^([\w-]+):\s*(.+)$', block, re.M))

def download(folder):
    """Copy a lone SKILL.md as is; zip a skill that has more files."""
    name = folder.name
    files = sorted(f for f in folder.rglob('*') if f.is_file() and f.name != '.DS_Store')
    dest = out/'skills'/name
    dest.mkdir(parents=True)
    if len(files) == 1:
        shutil.copy(files[0], dest/'SKILL.md')
        return f'skills/{name}/SKILL.md', 'SKILL.md'
    with zipfile.ZipFile(dest/f'{name}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(folder.parent))
    return f'skills/{name}/{name}.zip', f'{name}.zip'

skills = []
links = {}
for p in sorted(root.glob('skills/*/SKILL.md')):
    src = p.read_text(encoding='utf-8')
    name = p.parent.name
    links[name] = download(p.parent)
    skills.append((name, str(meta(src).get('description', '')), src))

def svg(d, cls='ic'):
    return f'<svg class="{cls}" viewBox="0 0 {"150 100" if cls=="logo" else "48 96"}" aria-hidden="true">{d}</svg>'
SK = svg('<circle cx="13" cy="13" r="13"/><path d="M28 0h20v26H28zM0 30h26v26H0z"/><path d="M28 56V30a20 26 0 0 1 0 26zm20-26v26H30z"/><path d="M22 60h4v36h-4z"/>')
IN = svg('<path d="M14 0h20v40h14L24 66 0 40h14z"/><path d="M0 70h10v16h28V70h10v26H0z"/>')
SO = svg('<path d="M0 0h48v44H0zM10 10v24h28V10z" fill-rule="evenodd"/><circle cx="24" cy="72" r="24"/><circle cx="24" cy="72" r="8" fill="#000"/>')
LOGO = svg('<path d="M0 100 50 0l50 100z"/><circle cx="108" cy="58" r="42"/><circle cx="108" cy="58" r="14" fill="#000"/>', 'logo')
def col(icon, title, links):
    return f'<div class="col">{icon}<div><h2>{title}</h2>' + ''.join(f'<a href="{h}">{t}</a>' for t,h in links) + '</div></div>'
header = ('<header><a class="word" href="#top">agent<br>skills</a>'
  + '<button type="button" class="toggle" popovertarget="menu" aria-label="menu"><svg class="dots" viewBox="0 0 24 6" aria-hidden="true"><circle cx="3" cy="3" r="3"/><circle cx="12" cy="3" r="3"/><circle cx="21" cy="3" r="3"/></svg></button><nav id="menu" popover>'
  + '<button type="button" class="toggle close" popovertarget="menu" popovertargetaction="hide">close</button>'
  + col(SK,'skills',[(e(n),'#skill-'+n) for n,_,_ in skills[:3]])
  + col(IN,'install',[('claude','#install'),('codex','#codex'),('other tools','#others')])
  + col(SO,'source',[('repository','#source'),('license','#source')])
  + '<p class="blurb">small instruction sets that teach an agent one job well. read them, copy them, use them with caution.</p>'
  + LOGO + '</nav></header>')

stages = ''.join(f'''<section class="stage" id="skill-{n}" data-q="{e((n+' '+d).lower())}">
{letter(n[0].lower(), n.lower())}
<div class="info"><h1>{e(n)}</h1><p>{e(d)}</p>
<div class="act"><a class="dl" href="{links[n][0]}" download="{links[n][1]}">download</a><details><summary>view skill</summary><button type="button" class="copy" hidden>copy</button><template>{e(src)}</template><div class="md">{render(src)}</div></details></div></div></section>''' for n,d,src in skills)

css = '''@font-face{font-family:Allo;src:url(fonts/Allo-Thin-Round0.woff2) format("woff2");font-weight:100;font-display:swap}
:root{--bg:#000;--fg:#d0d1d0;--dim:#8b8c8b;color-scheme:dark;box-sizing:border-box;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--fg);font:100 15px/1.25 Allo,system-ui,sans-serif;-webkit-text-stroke:.25px}
a{color:inherit;text-decoration:none}
*{outline:none!important;-webkit-tap-highlight-color:transparent}
::selection{background:#3d3d3d;color:#fff}
@media(hover:hover){a:hover{color:#fff;text-decoration:underline}button:hover,summary:hover{background:#1c1c1c}input:hover{background:#111}}
a:focus-visible,button:focus-visible,summary:focus-visible{background:#2e2e2e;color:#fff}
a:active,button:active,summary:active{background:#3d3d3d;color:#fff}
input:focus{background:#1a1a1a}
input::-webkit-search-cancel-button{-webkit-appearance:none;display:none}
pre:focus-visible{background:#141414}
[id]{scroll-margin-top:16px}
header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:28px;padding:18px 5vw}
.word,h2{font-size:30px;font-weight:100;line-height:1.1}
.col{display:flex;gap:10px;min-width:150px}.col a{display:block}h2{margin-bottom:16px}
.blurb{width:13em;font-size:11px;text-align:justify}
svg{fill:currentColor;flex:none}.ic{width:40px;height:80px;margin-top:4px}.logo{width:105px;height:70px}
#menu{display:contents;color:var(--fg)}.toggle{display:none}
.hero{display:grid;grid-template:repeat(7,var(--s))/repeat(5,var(--s));--s:min(13vw,7svh,70px);place-self:center;font-size:calc(var(--s)*.85);line-height:1;text-align:center}
.hero{-webkit-user-select:none;user-select:none;cursor:default}.hero b{font-weight:100;color:#666766}.hero .lit{color:#fff}
.stage{display:grid;grid-template-rows:minmax(65vh,1fr) auto;padding:0 5vw 48px;background:radial-gradient(ellipse 55% 40% at 50% 85%,#383938,#000)}
.stage[hidden]{display:none}
.dots{width:24px;height:6px;display:block;margin:8px 0}.none:not([hidden]){display:grid;justify-items:center;gap:8px;text-align:center;padding:12vh 20px}.none svg{width:120px;height:120px;margin-bottom:16px}.none h2{margin:0}.none button{margin-top:12px}
.act{position:relative}.dl{position:absolute;top:0;left:0;width:8em;border:1px solid var(--dim);padding:8px 0;text-align:center;user-select:none}.act summary{margin-left:calc(8em + 12px)}
@media(hover:hover){.dl:hover{background:#1c1c1c;text-decoration:none}}
h1{font-weight:100;font-size:22px}.info>p{max-width:60ch;color:var(--dim);margin:4px 0 14px}
summary,button{cursor:pointer}
summary{display:inline-block;list-style:none;border:1px solid var(--dim);padding:8px 16px;user-select:none}summary::-webkit-details-marker{display:none}summary::after{content:' +'}details[open] summary::after{content:' −'}
button,input{font:inherit;font-size:16px;color:inherit;background:none;border:1px solid var(--dim);padding:8px 16px}
details button{margin:14px 0}
.md{max-width:80ch;margin-top:14px;line-height:1.5;overflow-wrap:anywhere}
.md>*{margin:0 0 14px}.md h1,.md h2,.md h3,.md h4{font-weight:100;font-size:20px;line-height:1.3;margin:28px 0 10px}
.md ul,.md ol{padding-left:22px}.md li{margin-bottom:6px}.md strong{font-weight:100;color:#fff;-webkit-text-stroke:.6px}
.md hr{border:0;border-top:1px solid #333;margin:24px 0}.md blockquote{border-left:1px solid #666;padding-left:14px}
.md code{background:#1a1a1a;padding:1px 4px}.md pre{background:#111;padding:14px;overflow-x:auto}.md pre code{background:none;padding:0}
.md table{display:block;overflow-x:auto;border-collapse:collapse}.md th,.md td{border:1px solid #333;padding:6px 12px;font-weight:100}
.find{padding:0 5vw}
footer{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px;padding:48px 5vw;border-top:1px solid #333}
footer p{max-width:45ch;margin-top:8px}
#install{grid-column:1/-1}.tools{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:24px;margin-top:24px}h3{font-weight:100;font-size:19px}code{font:inherit;color:#fff;overflow-wrap:anywhere}
@media(max-width:759px){
header{align-items:center;padding:16px 20px}.word{font-size:24px}.toggle{display:block}
#menu{display:block;position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;border:0;background:#000;color:var(--fg);overflow:auto;overscroll-behavior:contain;padding:calc(16px + env(safe-area-inset-top,0px)) 20px calc(24px + env(safe-area-inset-bottom,0px))}
@supports selector(:popover-open){#menu:not(:popover-open){display:none}}
@supports not selector(:popover-open){#menu{position:static;height:auto;flex-basis:100%;padding:0}.toggle{display:none}}
.close{margin-left:auto}
.col{gap:24px;padding:24px 0;border-bottom:1px solid #2a2a2a}.col a{padding:10px 8px;font-size:18px}h2{margin-bottom:8px}
.blurb{margin:24px 0;font-size:13px}.logo{display:block}
.stage,.find,footer{padding-left:20px;padding-right:20px}.find input{width:100%}
header{flex-wrap:wrap}}'''

js = '''document.querySelector('.none button').onclick=()=>{const i=document.querySelector('.find input');i.value='';i.dispatchEvent(new Event('input'));i.focus()};
const m=document.getElementById('menu'),shut=()=>{if(m.matches(':popover-open'))m.hidePopover()};
m.addEventListener('click',ev=>{if(ev.target.closest('a'))shut()});
matchMedia('(min-width:760px)').addEventListener('change',shut);
const q=document.querySelector('.find');q.hidden=false;
q.firstElementChild.oninput=ev=>{const v=ev.target.value.toLowerCase().trim();let n=0;
document.querySelectorAll('.stage').forEach(s=>{s.hidden=!s.dataset.q.includes(v);n+=!s.hidden});
document.querySelector('.none').hidden=n>0};
document.querySelectorAll('.copy').forEach(b=>{b.hidden=false;b.onclick=async()=>{const t=b.nextElementSibling,p=t.nextElementSibling;
try{await navigator.clipboard.writeText(t.content.textContent);b.textContent='copied'}catch{getSelection().selectAllChildren(p);b.textContent='selected, now copy it'}}});'''

page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Agent skills</title><meta name="claude:search" content="A skills library website. Browse agent skills, read and copy each SKILL.md. Black page with thin type and letter-grid artwork.">
<link rel="preload" href="fonts/Allo-Thin-Round0.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style></head><body id="top">{header}
<div class="find" hidden><input type="search" placeholder="find a skill" aria-label="Find a skill"></div>
<main>{stages}<div class="none" hidden role="status"><svg viewBox="0 0 120 120" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="8"><circle cx="50" cy="50" r="42"/><path d="M82 82l30 30"/><path d="M36 66q14-12 28 0"/></g><circle cx="36" cy="40" r="6"/><circle cx="64" cy="40" r="9"/></svg><h2>nothing here</h2><p>No skills match your search.</p><button type="button">clear search</button></div></main>
<footer><div id="install"><h2>install</h2><p>Copy the skill’s whole folder into the location for your tool.</p><div class="tools"><div id=claude><h3>Claude Code</h3><p>All projects: <code>~/.claude/skills/</code><br>One project: <code>.claude/skills/</code></p></div><div id=codex><h3>Codex</h3><p>All projects: <code>~/.agents/skills/</code><br>One project: <code>.agents/skills/</code></p></div><div id=others><h3>Cursor</h3><p>All projects: <code>~/.cursor/skills/</code><br>One project: <code>.cursor/skills/</code></p></div><div><h3>GitHub Copilot in VS Code</h3><p>All projects: <code>~/.copilot/skills/</code><br>One project: <code>.agents/skills/</code></p></div><div><h3>OpenCode</h3><p>All projects: <code>~/.config/opencode/skills/</code><br>One project: <code>.opencode/skills/</code></p></div><div><h3>Claude app</h3><p>Zip the skill’s folder and upload it in the skills settings.</p></div></div></div>
<div id="source"><h2>source</h2><p><a href="{REPO}"><u>{REPO.removeprefix("https://")}</u></a><br>Skills are free to use, copy and modify, with no warranty. The Allo typeface is under the SIL Open Font License.</p></div></footer>
<script>{js}</script></body></html>'''
(out/'index.html').write_text(page, encoding='utf-8')
print(f'Built {len(skills)} skill(s) into {out}')
