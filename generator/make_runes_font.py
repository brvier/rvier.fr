# Builds static/fonts/rvier-runes.woff, the site's Elder Futhark face.
# Each rune is a list of strokes on a 600x700 grid, thickened into outlines.
# Run from the repository root: python3 generator/make_runes_font.py (needs fontTools).
import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
L,M,R,T=150,300,450,700
RUNES={
0x16A0:[[(L,0),(L,T)],[(L,560),(430,700)],[(L,340),(430,500)]],          # fehu
0x16A2:[[(L,0),(L,T),(R,520),(R,0)]],                                     # uruz
0x16A6:[[(L,0),(L,T)],[(L,540),(430,350),(L,160)]],                       # thurisaz
0x16A8:[[(L,0),(L,T),(430,540)],[(L,480),(430,320)]],                     # ansuz
0x16B1:[[(L,0),(L,T),(430,540),(L,380),(440,0)]],                         # raido
0x16B2:[[(430,580),(170,350),(430,120)]],                                 # kaunan
0x16B7:[[(L,T),(R,0)],[(R,T),(L,0)]],                                     # gebo
0x16B9:[[(L,0),(L,T),(430,540),(L,380)]],                                 # wunjo
0x16BA:[[(L,0),(L,T)],[(R,0),(R,T)],[(L,470),(R,250)]],                   # hagalaz
0x16BE:[[(M,0),(M,T)],[(170,480),(430,240)]],                             # naudiz
0x16C1:[[(M,0),(M,T)]],                                                   # isaz
0x16C3:[[(260,620),(130,450),(260,280)],[(340,420),(470,250),(340,80)]],  # jera
0x16C7:[[(M,0),(M,T)],[(M,T),(460,570)],[(M,0),(140,130)]],               # eihwaz
0x16C8:[[(L,0),(L,T),(390,540),(470,T)],[(L,0),(390,160),(470,0)]],       # perthro
0x16C9:[[(M,0),(M,T)],[(M,420),(130,T)],[(M,420),(470,T)]],               # algiz
0x16CA:[[(400,T),(190,470),(410,250),(200,0)]],                           # sowilo
0x16CF:[[(M,0),(M,T)],[(130,520),(M,T),(470,520)]],                       # tiwaz
0x16D2:[[(L,0),(L,T),(430,530),(L,350),(430,170),(L,0)]],                 # berkanan
0x16D6:[[(L,0),(L,T),(M,470),(R,T),(R,0)]],                               # ehwaz
0x16D7:[[(L,0),(L,T),(R,380)],[(R,0),(R,T),(L,380)]],                     # mannaz
0x16DA:[[(L,0),(L,T),(430,520)]],                                         # laguz
0x16DC:[[(M,580),(450,350),(M,120),(150,350),(M,580)]],                   # ingwaz
0x16DE:[[(L,0),(L,T),(R,0),(R,T),(L,0)]],                                 # dagaz
0x16DF:[[(170,0),(170,170),(M,T*0+460),(430,170),(430,0)],[(M,460),(450,580),(M,T),(150,580),(M,460)]], # othala
}
W=66;ADV=600
def ngon(cx,cy,r,n=12):
    return [(cx+r*math.cos(2*math.pi*k/n),cy+r*math.sin(2*math.pi*k/n)) for k in range(n)]
def rect(a,b,w):
    (x1,y1),(x2,y2)=a,b;dx,dy=x2-x1,y2-y1;l=math.hypot(dx,dy);nx,ny=-dy/l*w/2,dx/l*w/2
    return [(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)]
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def draw(pen,poly):
    if area(poly)>0: poly=poly[::-1]   # clockwise for TrueType
    pen.moveTo(tuple(map(round,poly[0])))
    for p in poly[1:]: pen.lineTo(tuple(map(round,p)))
    pen.closePath()
def glyph(strokes):
    pen=TTGlyphPen(None)
    for s in strokes:
        for a,b in zip(s,s[1:]): draw(pen,rect(a,b,W))
        for p in s: draw(pen,ngon(p[0],p[1],W/2))
    return pen.glyph()
def dot():
    pen=TTGlyphPen(None);draw(pen,ngon(300,330,52,8));return pen.glyph()
def empty(): return TTGlyphPen(None).glyph()
fb=FontBuilder(1000,isTTF=True)
names=['.notdef','space','uni16EB']+['uni%04X'%u for u in RUNES]
fb.setupGlyphOrder(names)
cmap={0x20:'space',0x16EB:'uni16EB'};cmap.update({u:'uni%04X'%u for u in RUNES})
fb.setupCharacterMap(cmap)
g={'.notdef':empty(),'space':empty(),'uni16EB':dot()};g.update({'uni%04X'%u:glyph(s) for u,s in RUNES.items()})
fb.setupGlyf(g)
fb.setupHorizontalMetrics({n:(ADV,(g[n].xMin if hasattr(g[n],'xMin') and g[n].numberOfContours else 0)) for n in names})
fb.setupHorizontalHeader(ascent=800,descent=-200)
fb.setupNameTable({'familyName':'Rvier Runes','styleName':'Regular','copyright':'Benoît Hervier, rvier.fr'})
fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
fb.setupPost()
fb.font.flavor='woff'
fb.save('static/fonts/rvier-runes.woff')
print('ok')
