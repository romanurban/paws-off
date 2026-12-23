"""Builds the itch.io zip from the game (../index.html, or ../cat-sim/index.html): bundles fonts and fits the layout to the itch frame.
Usage: python3 build.py <folder holding fredoka.woff2 and nunito.woff2>"""
import re, sys, zipfile, pathlib
here = pathlib.Path(__file__).resolve().parent
fonts = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here / 'fonts'
# Game source: the repo keeps it at the root (index.html), the project folder at cat-sim/index.html
src = here.parent / 'index.html'
if not (src.exists() and 'id="mStart"' in src.read_text()):
    src = here.parent / 'cat-sim' / 'index.html'
s = src.read_text()
s, n = re.subn(r'<link[^>]*fonts\.googleapis\.com[^>]*>\n?', '', s)
assert n == 2, n
# home-screen files are not in the zip
s = re.sub(r'<link rel="(?:manifest|apple-touch-icon)"[^>]*>\n?', '', s)
s = re.sub(r'<meta name="(?:apple-)?mobile-web-app[^>]*>\n?', '', s)
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
s = s.replace('<title>Paws Off! Cat apartment game</title>', '<title>Paws Off!</title>')
css = """<style>
@font-face{font-family:Fredoka;src:url(fonts/fredoka.woff2) format('woff2');font-weight:300 700}
@font-face{font-family:Nunito;src:url(fonts/nunito.woff2) format('woff2');font-weight:200 1000}
/* itch.io frame: everything fits the window, no page scrolling */
header{display:none}
@media(min-width:901px){
html,body{height:100%;overflow:hidden}
.wrap{max-width:none;height:100vh;padding:10px;gap:10px;grid-template-columns:minmax(0,1fr) 270px;grid-template-rows:minmax(0,1fr)}
.wrap>section{display:flex;flex-direction:column;min-height:0}
.view{aspect-ratio:auto;max-height:none;flex:1;min-height:0}
aside{overflow:auto;gap:8px;scrollbar-width:thin}
aside section{padding:9px 12px}aside h3{font-size:16px;margin:0 0 4px}
#goals{gap:2px}#goals li{font-size:13px;line-height:1.25;gap:8px}#goals li::before{width:15px;height:15px;border-radius:5px;background-size:12px}
.bar{margin:3px 0;font-size:13px}.bar div{height:9px}#who{font-size:13px}#hid{margin:4px 0 0;font-size:13px}aside .tip{display:none}
.menu{padding:8px}.card{padding:14px 20px;max-width:680px}.card p{margin-bottom:8px}.keys{margin-bottom:10px;font-size:13px;gap:3px 12px}
}
/* itch has its own fullscreen button and phone launcher */
#fs{display:none}
@media(max-width:600px){.hud>span{white-space:nowrap}}
@media(max-width:900px){.wrap{padding:6px}.view{max-height:none;aspect-ratio:auto;height:calc(100svh - 70px)}}
</style>
</head>"""
assert s.count('</head>') == 1
s = s.replace('</head>', css)
assert 'googleapis' not in s
with zipfile.ZipFile(here / 'paws-off-itch.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('index.html', s)
    for f in ('fredoka', 'nunito'):
        z.write(fonts / f'{f}.woff2', f'fonts/{f}.woff2')
