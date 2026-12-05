"""Makes the Creations box art mockups (newspaper ad A, poster B, marquee C) as SVG, then PNG.

Needs rsvg-convert and the fonts Liberation Serif, DejaVu Serif and TeX Gyre Termes.
Inputs are the owner's own screenshot (candidate-04) and its pencil sketch (candidate-06),
which show Bethesda's art and are kept OUTSIDE the repos (see photo-candidates/README.md).
Usage: python3 build/art/make_box_art.py [PHOTO_DIR] [OUT_DIR]
The outputs embed those pictures, so they stay in the git-ignored work/ folder.
"""
import subprocess, math, os, sys
P=(sys.argv[1] if len(sys.argv)>1 else os.path.expanduser("~/Games/mo2-lint/tools/our-assets/photo-candidates"))+"/"
OUT=sys.argv[2] if len(sys.argv)>2 else "work/renders/box-art"
os.makedirs(OUT,exist_ok=True)
import base64
def uri(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
SRC_COL=uri(P+"candidate-04-source-screenshot.png"); SRC_PEN=uri(P+"candidate-06-screenshot-pencil-clean.png")
S="font-family:'Liberation Serif',serif;font-weight:bold"
C="font-family:'DejaVu Serif',serif;font-weight:bold"

A=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="1024" viewBox="0 0 1024 1024">
<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .3  0 0 0 0 .28  0 0 0 .16 0"/></filter>
<filter id="blot" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.008 0.02" numOctaves="3" seed="12"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .46  0 0 0 .55 -.15"/></filter>
<filter id="ink" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" result="d"/><feGaussianBlur in="d" stdDeviation="0.55" result="b"/>
<feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="21" result="s"/><feColorMatrix in="s" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -16 12.6" result="sp"/><feComposite in="b" in2="sp" operator="in"/></filter>
<clipPath id="c"><rect x="430" y="434" width="534" height="528"/></clipPath></defs>
<rect width="1024" height="1024" fill="#e4e2d9"/><rect width="1024" height="1024" filter="url(#blot)"/><rect width="1024" height="1024" filter="url(#paper)"/>
<g filter="url(#ink)" fill="#1d1d1b" stroke="none">
<rect x="28" y="28" width="968" height="7"/><rect x="28" y="989" width="968" height="7"/><rect x="28" y="28" width="7" height="968"/><rect x="989" y="28" width="7" height="968"/>
<rect x="44" y="44" width="936" height="2"/><rect x="44" y="978" width="936" height="2"/><rect x="44" y="44" width="2" height="936"/><rect x="978" y="44" width="2" height="936"/>
<text x="512" y="90" text-anchor="middle" style="{S};font-size:25px;letter-spacing:6px">BY ORDER OF THE MISTRESS OF MYSTERY</text>
<rect x="70" y="104" width="884" height="4"/><rect x="70" y="112" width="884" height="1.5"/>
<text x="512" y="204" text-anchor="middle" style="{S};font-size:100px" stroke="#1d1d1b" stroke-width="2">THE REGALIA</text>
<text x="512" y="300" text-anchor="middle" style="{S};font-size:100px" stroke="#1d1d1b" stroke-width="2">OF MYSTERY</text>
<text x="512" y="396" text-anchor="middle" style="{S};font-style:italic;font-size:100px" stroke="#1d1d1b" stroke-width="2">RETURNS!</text>
<rect x="70" y="412" width="884" height="1.5"/><rect x="70" y="419" width="884" height="4"/>
<rect x="410" y="436" width="1.5" height="504"/>
<g style="font-family:'Liberation Serif',serif;font-size:29px">
<text x="70" y="488"><tspan style="font-weight:bold;font-style:italic;font-size:30px;letter-spacing:1px">FOUND</tspan> on a rooftop near</text>
<text x="70" y="524">Hubris Comics, Boston: one</text>
<text x="70" y="560">sword, one pistol, one dress,</text>
<text x="70" y="596">one veil and one locket. All</text>
<text x="70" y="632">in poor repair.</text>
<text x="70" y="694">Re-assemble.</text></g>
<rect x="70" y="790" width="320" height="2"/>
<text x="70" y="842" style="{S};font-style:italic;font-size:23px;letter-spacing:2px">REQUIRES NUKA-WORLD</text>
<text x="70" y="874" style="font-family:'Liberation Serif',serif;font-style:italic;font-size:21px;letter-spacing:1px">No scripts. Light plugin.</text>
<text x="70" y="944" style="font-family:'Liberation Serif',serif;font-size:19px;letter-spacing:3px">A MOD FOR FALLOUT 4</text>
</g>
<g clip-path="url(#c)"><image href="{SRC_PEN}" x="440" y="426" width="520" height="650" preserveAspectRatio="xMidYMin slice" style="mix-blend-mode:multiply"/></g>
</svg>'''

B=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="1024" viewBox="0 0 1024 1024">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset=".2" stop-color="#000" stop-opacity="0"/><stop offset=".52" stop-color="#000" stop-opacity="0"/><stop offset=".82" stop-color="#000" stop-opacity=".92"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0"/><stop offset=".5" stop-color="#e2b23c"/><stop offset="1" stop-color="#8a5c12"/></linearGradient></defs>
<image href="{SRC_COL}" x="-4" y="-10" width="1032" height="1119" preserveAspectRatio="xMidYMin slice"/>
<rect width="1024" height="1024" fill="url(#g)"/>
<text x="512" y="80" text-anchor="middle" textLength="880" style="{S};font-size:32px;letter-spacing:5px" fill="#f3e6bd">FIVE BROKEN RELICS.  ONE LAST MYSTERY.</text>
<text x="512" y="810" text-anchor="middle" textLength="920" lengthAdjust="spacingAndGlyphs" style="{C};font-size:150px" fill="url(#gold)" stroke="#2a1a00" stroke-width="3">REGALIA</text>
<text x="512" y="910" text-anchor="middle" textLength="920" lengthAdjust="spacingAndGlyphs" style="{C};font-size:100px" fill="url(#gold)" stroke="#2a1a00" stroke-width="3">OF MYSTERY</text>
<text x="512" y="976" text-anchor="middle" style="{S};font-size:24px;letter-spacing:8px" fill="#d9c58a">A FALLOUT 4 MOD · REQUIRES NUKA-WORLD</text>
</svg>'''

bulbs=""
def bulb(x,y,i): return f'<circle cx="{x}" cy="{y}" r="9" fill="#fff4c2" opacity="{.95 if i%2==0 else .55}"/><circle cx="{x}" cy="{y}" r="15" fill="#ffd45a" opacity=".18"/>'
i=0
for k in range(0,21):
    x=60+k*45.4
    bulbs+=bulb(x,52,i)+bulb(x,972,i+1); i+=1
for k in range(1,20):
    y=52+k*46
    bulbs+=bulb(60,y,i)+bulb(964,y,i+1); i+=1
Cc=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="1024" viewBox="0 0 1024 1024">
<defs><linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0"/><stop offset=".5" stop-color="#e2b23c"/><stop offset="1" stop-color="#8a5c12"/></linearGradient>
<radialGradient id="bg" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#16342a"/><stop offset="1" stop-color="#050c09"/></radialGradient>
<clipPath id="arch"><path d="M232 900 V580 A280 280 0 0 1 792 580 V900 Z"/></clipPath></defs>
<rect width="1024" height="1024" fill="url(#bg)"/>
<rect x="60" y="52" width="904" height="920" fill="none" stroke="url(#gold)" stroke-width="6"/><rect x="84" y="76" width="856" height="872" fill="none" stroke="url(#gold)" stroke-width="2"/>
{bulbs}
<text x="512" y="190" text-anchor="middle" textLength="700" lengthAdjust="spacingAndGlyphs" style="{C};font-size:96px" fill="url(#gold)">REGALIA</text>
<text x="512" y="262" text-anchor="middle" textLength="700" lengthAdjust="spacingAndGlyphs" style="{C};font-size:62px;letter-spacing:6px" fill="url(#gold)">OF MYSTERY</text>
<g clip-path="url(#arch)"><image href="{SRC_COL}" x="232" y="300" width="560" height="600" preserveAspectRatio="xMidYMin slice"/></g>
<path d="M232 900 V580 A280 280 0 0 1 792 580 V900 Z" fill="none" stroke="url(#gold)" stroke-width="5"/>
<text x="512" y="928" text-anchor="middle" style="{S};font-size:22px;letter-spacing:6px" fill="#e8d48f">NOW SHOWING IN THE COMMONWEALTH</text>
</svg>'''

import re
def head(fam,size):
    out=A
    for t in ("THE REGALIA","OF MYSTERY","RETURNS!"):
        m=re.search(r'<text [^>]*>'+re.escape(t)+'</text>',out)
        new=m.group(0).replace("font-family:'Liberation Serif',serif",f"font-family:'{fam}',serif").replace("font-size:100px",f"font-size:{size}px")
        out=out.replace(m.group(0),new)
    return out
Atermes=head("TeX Gyre Termes",108); Aschola=head("TeX Gyre Schola",92)
for n,s in (("A-newspaper-ad",Atermes),("B-movie-poster",B),("C-marquee",Cc)):
    open(f"{OUT}/{n}.svg","w").write(s)
    subprocess.run(["rsvg-convert","-o",f"{OUT}/{n}.png",f"{OUT}/{n}.svg"],check=True)
print("ok")
