# Builds static/images/NewLogo-anim.svg from static/images/NewLogo.svg.
# In NewLogo.svg the flame and the forge are one outline (subpath 34 of the
# first path). This cuts it at the two junctions with straight segments,
# keeping every original curve, so the flame can be coloured and animated.
# Run from the repository root: python3 generator/make_logo_anim.py
import re
s=open('static/images/NewLogo.svg').read()
paths=[]
for m in re.finditer(r'<path(.*?)/>',s,re.S):
    a=m.group(1); paths.append((re.search(r'id="([^"]*)"',a).group(1),re.search(r' d="([^"]*)"',a).group(1)))
num=r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?'
def split(d):
    toks=re.findall(r'[MmLlHhVvCcSsQqTtZz]|'+num,d)
    i=0;cmd=None;cx=cy=0;sx=sy=0;subs=[];cur=None
    def nxt():
        nonlocal i
        v=float(toks[i]);i+=1;return v
    while i<len(toks):
        t=toks[i]
        if re.match('[A-Za-z]',t): cmd=t;i+=1
        elif cmd is None: raise Exception
        c=cmd
        if c in 'Mm':
            x,y=nxt(),nxt()
            if c=='m': x+=cx;y+=cy
            cx,cy=x,y;sx,sy=x,y
            cur=[('M',[x,y])];subs.append(cur)
            cmd='l' if c=='m' else 'L'
        elif c in 'Ll':
            x,y=nxt(),nxt()
            if c=='l':x+=cx;y+=cy
            cx,cy=x,y;cur.append(('L',[x,y]))
        elif c in 'Hh':
            x=nxt(); x= x+cx if c=='h' else x; cx=x; cur.append(('L',[cx,cy]))
        elif c in 'Vv':
            y=nxt(); y= y+cy if c=='v' else y; cy=y; cur.append(('L',[cx,cy]))
        elif c in 'Cc':
            p=[nxt() for _ in range(6)]
            if c=='c': p=[p[0]+cx,p[1]+cy,p[2]+cx,p[3]+cy,p[4]+cx,p[5]+cy]
            cx,cy=p[4],p[5];cur.append(('C',p))
        elif c in 'Qq':
            p=[nxt() for _ in range(4)]
            if c=='q': p=[p[0]+cx,p[1]+cy,p[2]+cx,p[3]+cy]
            cx,cy=p[2],p[3];cur.append(('Q',p))
        elif c in 'Zz':
            cur.append(('Z',[]));cx,cy=sx,sy
            # next command after z: if numbers follow without command... unlikely
            if i<len(toks) and not re.match('[A-Za-z]',toks[i]): raise Exception('num after z')
    return subs
def fmt(c,p): return c+' '.join('%.4f'%v for v in p)
subs=split(paths[0][1])
text=split(paths[1][1])
s34=subs[34]
assert s34[4][0]!='Z'
end=lambda k:s34[k][1][-2:]
flame='M'+' '.join('%.4f'%v for v in end(4))+''.join(fmt(c,p) for c,p in s34[5:23])+'Z'
tongue='M'+' '.join('%.4f'%v for v in end(31))+''.join(fmt(c,p) for c,p in s34[32:37])+'Z'
forge=''.join(fmt(c,p) for c,p in s34[0:5])+fmt('L',end(22))+''.join(fmt(c,p) for c,p in s34[23:32])+fmt('L',end(36))+''.join(fmt(c,p) for c,p in s34[37:])
main=''.join(''.join(fmt(c,p) for c,p in sp) if i!=34 else forge for i,sp in enumerate(subs))
txt=''.join(''.join(fmt(c,p) for c,p in sp) for sp in text)
T='translate(-48.953846,-73.219526)'
inc=(f'<g transform="{T}"><g class="lg-main"><path d="{main}"/><path d="{txt}"/></g>'
     f'<g class="lg-flame"><path d="{flame}"/><path d="{tongue}"/></g></g>')
css=('.lg-main path{fill:#ebdbb2}'
 '.lg-flame path{fill:#fe8019;transform-box:fill-box;transform-origin:50% 100%;animation:f 1.6s ease-in-out infinite}'
 '.lg-flame path+path{animation-duration:1.25s;animation-delay:-.4s}'
 '@keyframes f{0%,100%{transform:scale(1,1);fill:#fe8019}40%{transform:scale(.96,1.07) skewX(-2deg);fill:#fabd2f}70%{transform:scale(1.02,.95) skewX(1deg)}}'
 '@media (prefers-reduced-motion:reduce){.lg-flame path{animation:none}}')
svg=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128.92917 129.75887" width="488" height="491">'
     '<title>rvier.fr: Forge. Code. Innovate.</title><style>'+css+'</style>'+inc+'</svg>')
open('static/images/NewLogo-anim.svg','w').write(svg)
