# REFACE GRAFICA: din „machetă de plastic” în fermă pictată, caldă și densă

Oprește producția de sprite-uri noi. Grafica de acum nu este ce am cerut. Corectează stilul pe un set mic, arată-mi, apoi refă tot. Regulile jocului, economia, salvarea și bundle ID-urile rămân neatinse.

Acest text înlocuiește secțiunea 7 din `SPEC.md` acolo unde se contrazic. Salvează-l ca `STIL.md` și recitește-l înainte de fiecare set de grafică.

## 1. Ce vreau

Senzația vizuală a unui joc de fermă premium de telefon, din familia Hay Day: arată **ca o ilustrație pictată**, nu ca un render 3D. Privitorul nu trebuie să se gândească la Blender.

- lumină de amiază caldă, umbre moi, scurte și colorate;
- culori saturate și vesele, cu galben în verde și roșu în maro;
- vegetație foarte deasă, cu mii de fire și frunze;
- fiecare suprafață are variație: adâncituri închise, muchii deschise, urme fine de pensulă;
- animale caraghioase, cu ochi mari și expresie, recognoscibile după siluetă.

**Stilul da, desenele lor nu.** Repo-ul este public. Folosește captura din Hay Day doar ca să compari lumina, densitatea, saturația și nivelul de finisaj. Nu copia personaje, clădiri, logo sau icoane și nu pune capturi din joc în repo. Personajele rămân cele deja inventate: găina cu basma albastră, vaca cu floare, oaia cu căciulă, casa cu brâu albastru, cuptorul de lut, camioneta bleu.

## 2. Ce este greșit acum

Am rulat codul din `ArtPipeline` și am comparat cu referința.

| Problemă | Cauza din cod | Ce trebuie |
|---|---|---|
| Totul pare plastic | `mat()` are o singură culoare, plus `coat=.25` | material pictat: AO colorat, muchii deschise, pensulă |
| Lumină rece, umbre negre și lungi | cer albastru (.62, .74, 1), soare 3.9 | cer cald, soare mai slab și mai lat |
| Iarba este un verde mentă plat | un plan cu `iarba` | 3 tonuri de verde-gălbui, granulație, smocuri |
| Grâul are 22 de fire pe celulă, într-un singur rând | `wheat()` | lan compact, cu sute de fire, fără pământ vizibil |
| Copacul este un ciorchine de bile | `canopy()` | frunze reale, în 4 tonuri |
| Pământ gri-maro | `#94623d`, `#7d5033` | maro-roșcat cald |
| Animalele au ochi cât un punct | `eyes()` | ochi mari, albi, cu pupilă și expresie |
| Morcovii și porumbul sunt rânduri rare | `ROW` și puține plante | parcele pline |

Măsurători, ca ținte de verificat:

| Zonă | Referință | Acum | Țintă |
|---|---|---|---|
| Iarbă, nuanță HSV | 70° | 92° | 68–78° |
| Iarbă, micro-contrast* | 7,7 | 2,9 | 5–8 |
| Grâu, nuanță | 52° | 70° | 46–54° |
| Grâu, luminozitate V | 0,94 | 0,60 | 0,85–0,95 |
| Drum și pământ, nuanță | 29–31° | 36° | 22–32° |

*Micro-contrast = abaterea standard a (luminanță − luminanță cu blur gaussian de 4 px), pe scara 0–255.

## 3. Cod de pornire, deja testat

Codul din anexă a rulat pe `bpy` 5.x cu modelele tale actuale și a dus nuanța ierbii la 75°, micro-contrastul la 5,2 și grâul la 49° și V 0,88. Salvează-l ca `ArtPipeline/pictat.py`, apoi integrează-l curat în `kit.py`, în loc de `patch()`. Este punctul de plecare, nu plafonul.

Ce am aflat din încercări, ca să nu repeți greșelile:

- **Pete de pensulă prea puternice (peste ~0,05) fac pereții murdari.** La clădiri ține-le subtile.
- **AO pe plante dese le înnegrește.** La vegetație: `ao=0` și puțină lumină proprie: 0,24 la spice, 0,10 la tulpini. La 0,42 grâul se arde.
- **Smocurile de iarbă au aproape culoarea ierbii.** Dacă sunt mai închise, par buruieni.
- Frunzele se sortează pe înălțime: tonurile închise jos și în interior, cele deschise sus.
- Folosește prototipuri unite într-un singur mesh și instanțe, altfel randarea devine foarte lentă.

## 4. Lumină și umbre

- Pornește de la: cer (1, .95, .86) la 0,72; soare 2,75, culoare (1, .93, .78), unghi 0,35; umplere caldă 0,55.
- Umbra pe sol: moale, scurtă, verde-închis pe iarbă și maro pe pământ, niciodată neagră sau albastră. Se exportă separat, cu opacitate de aproximativ 35–45%.
- Fiecare obiect are și o umbră de contact îngustă la bază, ca să nu plutească.
- Aceeași direcție a luminii în toate sprite-urile.

## 5. Teren

- Iarba: textură mare, fără repetiție vizibilă, cu zone deschise și închise, smocuri rare, flori mici, pietricele, trifoi.
- **Nicio margine dreaptă.** Pământul, drumul și curțile au margine neregulată, cu fire de iarbă care trec peste ea. Scoate plăcile gri și roșii de sub clădiri; pune pământ bătătorit și pietre plate, care se pierd în iarbă.
- Drumul: maro-portocaliu cald, urme de roți, pietricele, dungi fine pe direcția de mers.
- Solul arat: brazde rotunjite, bulgări, creste deschise și șanțuri închise.

## 6. Culturi

O cultură coaptă trebuie să arate ca **o masă bogată care umple parcela**, nu ca plante numărabile.

- Sprite-ul fiecărei parcele depășește marginile, astfel încât parcelele vecine se contopesc într-un lan continuu. Minimum 3 variante pe stadiu, alese după poziție, ca să nu se vadă repetiția.
- Marginea din față a lanului arată tulpinile și o umbră caldă la bază.
- Grâu: 400–520 de fire pe celulă, spice mari cu mustăți, vârfuri aproape galben-lămâie. Porumb: tufe dese, știuleți mari și vizibili. Morcovi: frunziș plin, umeri portocalii mari.
- Rodul este exagerat cu 40–60% față de realitate. La dimensiunea de pe ceas trebuie să recunosc cultura dintr-o privire.
- 4 stadii cu siluete și culori clar diferite.
- La recoltare: firele se culcă, sar paie și boabe, rămâne miriște pentru o clipă.

## 7. Animale și oameni

- Capul 35–45% din volum, corp rotunjit, picioare subțiri. Forme asimetrice, nu sfere lipite: burtă lăsată, piept ieșit, gât curbat.
- Ochii: albi, mari, ieșiți puțin din cap, cu pupilă și un punct de lumină. **Pleoapele dau expresia**: găina speriată, vaca plictisită, porcul fericit, oaia năucă, capra suspicioasă. `bigeyes()` din anexă nu are pleoape; adaugă-le.
- Blană, pene și lână din smocuri cu direcție, nu suprafață netedă. Obraji, bot și urechi cu ton mai cald.
- Animația are personalitate: clipit, privit în lateral, ciugulit, scuturat, strănutat. Anticipare și revenire elastică.
- Modelul funcționează dacă îl recunosc ca siluetă neagră de 40 px.

## 8. Clădiri și obiecte

- Proporții ușor caraghioase: acoperiș supradimensionat, pereți ușor umflați sau înclinați, uși și ferestre mari. Fără linii perfect drepte și fără unghiuri perfecte.
- Grosimi generoase: scânduri, rame și țigle de 1,5–2 ori mai groase decât acum, cu rotunjire și muchie deschisă. Detaliul sub 2 px pe ceas se scoate.
- Lemn cu fibră pictată, noduri și capete mai deschise. Țigle cu 3–4 nuanțe și câteva strâmbe. Tencuială curată, cu umbră caldă sub streașină.
- Acoperișul morii seamănă acum cu frișcă maro: refă-l din șindrilă sau stuf.
- În jurul fiecărei clădiri: butoaie, lădițe, saci, flori, unelte.
- O clădire care lucrează se vede: abur, scântei, o parte care se mișcă.

## 9. Compoziție și interfață

- Ferma nu are goluri mari. La orice poziție a camerei se văd cel puțin 3 tipuri de lucruri: cultură, construcție sau animal, vegetație.
- Obiectele stau aproape unul de altul și se suprapun puțin.
- Interfața: butoane rotunde, pictate, cu contur gros, volum și umbră. Pictograme mari pe crem și galben. Numere albe, groase, cu contur închis.
- Pictogramele produselor se randează separat, din apropiere, cu contur alb. Nu micșora obiectele din scenă.

## 10. Performanța rămâne

Totul este prerandat, deci densitatea nu costă nimic pe ceas: un lan cu 500 de fire este tot un sprite. Rămân valabile bugetele din `SPEC.md` pentru 60 FPS, memorie și atlasuri. Vântul: câteva cadre sau o deformare ușoară a sprite-ului, nu fire animate separat. Dacă memoria nu ajunge, reduci variantele, nu calitatea.

## 11. Ordinea de lucru

**Pasul A: o singură scenă de probă.** Iarbă, drum, 9 parcele (grâu, porumb, morcovi), o găină, o vacă, brutăria, casa, un copac, camioneta. Randezi exact 416 × 496 px, la zoom de lucru, plus aceeași scenă mărită de 3 ori.

Pune `inainte.png` și `dupa.png` în `capturi/stil/`, comite-le și trimite-mi-le aici. **Nu genera restul până nu spun „da”.** Între timp lucrează la cod.

Înainte să mi-o trimiți:

1. Uită-te la imagine lângă referința mea și scrie cele mai mari 5 diferențe de calitate. Repară-le. Repetă de cel puțin 3 ori.
2. Verifică cifrele din secțiunea 2.
3. Răspunde sincer la fiecare: pare plastic? văd bile sau cutii? văd pământ prin grâul copt? văd margini drepte în iarbă? sunt umbre negre? par murdari pereții? Un singur „da” înseamnă că nu este gata.

**Pasul B**, după „da”: culturile, animalele, clădirile, decorul, interfața, icoana aplicației, în această ordine. După fiecare grup îmi trimiți o planșă cu toate sprite-urile și o captură din joc.

**Gata înseamnă:** toate sprite-urile vechi sunt înlocuite, niciunul nu folosește vechiul `mat()` plat, capturile din simulator arată la fel de bine ca randările din Blender, iar bugetele de performanță sunt respectate.

Începe cu pasul A.

## Anexă: `ArtPipeline/pictat.py`

```python
"""Material pictat + vegetație deasă. Test pe ArtPipeline existent."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import kit, colorsys
from kit import *
def shift(c,dh=0,ks=1,kv=1):
    r,g,b=[(1.055*x**(1/2.4)-.055 if x>.0031308 else 12.92*x) for x in c[:3]]; h,s,v=colorsys.rgb_to_hsv(r,g,b)
    r,g,b=colorsys.hsv_to_rgb((h+dh)%1,min(1,s*ks),min(1,v*kv)); return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in (r,g,b))+(1,)
_p={}
def paint(c,rough=.55,metal=0.,glow=0.,coat=0.,sss=0.,noise=0.,alpha=1.,edge=.6,ao=.6,brush=.035):
    """Culoare de bază, umbră caldă în adâncituri (AO), muchii deschise (Bevel), pete de pensulă."""
    k=(c,rough,metal,glow,sss,noise,alpha,edge,ao,brush)
    if k in _p: return _p[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    col=hexc(PAL.get(c,c)); h=colorsys.rgb_to_hsv(*col[:3])[0]
    warm=-.045 if .12<h<.5 else (.03 if h>.9 else -.02)
    dark=shift(col,warm,1.25,.50); light=shift(col,.012,.62,1.30)
    def mix(f,a,bb,mode='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for s,v in ((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],bb)):
            if hasattr(v,'links'): L.new(v,s)
            else: s.default_value=v
        return n.outputs[2]
    def rng(v,a,b1,c1,d):
        n=N.new('ShaderNodeMapRange'); L.new(v,n.inputs[0]); [setattr(n.inputs[i+1],'default_value',x) for i,x in enumerate((a,b1,c1,d))]; return n.outputs[0]
    A=N.new('ShaderNodeAmbientOcclusion'); A.inputs['Distance'].default_value=.22; A.samples=8
    cur=mix(rng(A.outputs['AO'],.25,.95,ao,0),col,dark)
    g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=7; t.inputs['Detail'].default_value=4; L.new(g.outputs['Position'],t.inputs['Vector'])
    cur=mix(rng(t.outputs[0],.42,.62,0,brush*3),cur,light); cur=mix(rng(t.outputs[0],.5,.35,0,brush*3),cur,dark)
    bv=N.new('ShaderNodeBevel'); bv.samples=6; bv.inputs['Radius'].default_value=.028
    d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bv.outputs[0],d.inputs[0]); L.new(g.outputs['Normal'],d.inputs[1])
    cur=mix(rng(d.outputs['Value'],.985,.86,0,edge),cur,light)
    L.new(cur,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal*.6; b.inputs['Alpha'].default_value=alpha
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    if glow: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=glow
    _p[k]=m; return m
VEG=dict(edge=0,ao=0,brush=0,rough=.8)
def inst(protos,items):
    for i,(p,s,r) in enumerate(items):
        q=protos[i%len(protos)]; o=bpy.data.objects.new('i',q.data); o.matrix_world=Matrix.LocRotScale(Vector(p),__import__('mathutils').Euler(r),Vector((s,s,s))); bpy.context.scene.collection.objects.link(o)
def join(f):
    with Rec() as r: f()
    dg=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); bm=bmesh.new(); mats=[]
    for o in r.o:
        if o.type not in('MESH','CURVE'): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); mt=me.materials[0]
        if mt not in mats: mats.append(mt)
        n=len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for fc in bm.faces[n:]: fc.material_index=mats.index(mt); fc.smooth=True
    for o in r.o: bpy.data.objects.remove(o,do_unlink=True)
    me=bpy.data.meshes.new('j'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]
    o=bpy.data.objects.new('j',me); bpy.context.scene.collection.objects.link(o); o.location=(0,0,-50); return o
def wheat_protos():
    out=[]
    for k,(c,e) in enumerate((('#e8a51a','#ffd02a'),('#e0940f','#ffc21a'),('#f2b52a','#ffe25a'))):
        def f():
            r=random.Random(k); tube(paint(c,glow=.10,**VEG),[(0,0,0),(.01,0,.26),(.05,.01,.47)],.011,.008,6)
            for i in range(5):
                for s in (1,-1): ball(paint(e,glow=.24,**VEG),.024,(.045+.012*i,s*.014,.45+.032*i),(.8,.8,1.35),(0,.4,0),8)
            for i in range(4): leaf(paint(e,glow=.24,**VEG),.13,.008,(.06,0,.56),(j(r,.5),.35+j(r,.4),j(r,2)),.1,3)
            leaf(paint(c,glow=.10,**VEG),.26,.016,(0,0,.08),(0,.3,k*2.),.7,4)
        out.append(join(f))
    return out
def j(r,a): return (r.random()-.5)*2*a
def wheat_field(P,x0,y0,x1,y1,seed=1,dens=330):
    r=random.Random(seed); it=[]
    for _ in range(int(dens*(x1-x0)*(y1-y0))): it.append(((r.uniform(x0,x1),r.uniform(y0,y1),.0),r.uniform(.85,1.2),(j(r,.16),j(r,.16),r.uniform(-1.2,1.2))))
    inst(P,it)
def leafy(center,R,cols,n=750,seed=1,size=.12,flat=.85,core=True):
    r=random.Random(seed); lobes=[(Vector((0,0,.12*R)),R*.72)]+[(Vector((R*.5*math.cos(a),R*.5*math.sin(a),R*z)),R*.5) for a,z in ((.3,.0),(1.5,.15),(2.7,.0),(3.9,.1),(5.1,-.05),(.9,.5),(3.3,.5))]
    P=[join(lambda c=c:leaf(paint(c,glow=.12,**VEG),size,size*.36,bend=.5,seg=4)) for c in cols]
    if core:
        for p,q in lobes: ball(paint(cols[0]),q*.86,Vector(center)+p)
    it=[]
    for i in range(n):
        p,q=lobes[i%len(lobes)]; d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.25,1))).normalized(); pos=p+d*q*r.uniform(.84,1.02)
        lvl=pos.z/R; e=(d+Vector((0,0,-.55))).normalized().to_track_quat('Z','Y').to_euler(); it.append((Vector(center)+pos,r.uniform(.8,1.25),tuple(e),lvl+j(r,.35)))
    it.sort(key=lambda t:t[3]); m=len(cols); step=max(1,n//m)
    for k in range(m): inst([P[k]],[t[:3] for t in it[k*step:(k+1)*step if k<m-1 else n]])
def ground(sz=9,res=1):
    m=bpy.data.materials.new('g'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; g=N.new('ShaderNodeNewGeometry')
    def noise(s,d=4):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; L.new(g.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=hexc('#84b02c'); e[1].position=.64; e[1].color=hexc('#b0cf46'); x=e.new(.5); x.color=hexc('#99c035'); L.new(noise(.9),r.inputs[0])
    r2=N.new('ShaderNodeValToRGB'); f=r2.color_ramp.elements; f[0].position=.4; f[0].color=(.86,.88,.8,1); f[1].position=.62; f[1].color=(1.08,1.07,1.0,1); L.new(noise(16,6),r2.inputs[0])
    q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=.8; L.new(r.outputs[0],q.inputs[6]); L.new(r2.outputs[0],q.inputs[7]); b=N['Principled BSDF']; L.new(q.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
    plane(30,m)
def tufts(n,area,seed=2,avoid=()):
    r=random.Random(seed); P=[]
    for c in ('#a3cc36','#b3d844','#93bf2c'):
        P.append(join(lambda:[leaf(paint(c,glow=.3,**VEG),.11,.014,(j(r,.05),j(r,.05),0),(j(r,.3),j(r,.3),r.random()*6.3),.5,4) for _ in range(9)]))
    it=[]
    while len(it)<n:
        x,y=r.uniform(*area[:2]),r.uniform(*area[2:])
        if any(a<x<b and c<y<d for a,b,c,d in avoid): continue
        it.append(((x,y,0),r.uniform(.6,1.2),(0,0,r.random()*6.3)))
    inst(P,it)
def bigeyes(x,y,z,r=.024,happy=False,_o=None):
    R=r*2.1
    for s in (1,-1):
        if happy: tube('negru',[(x,s*y-R*.8,z-r*.4),(x+.01,s*y,z+r*1.2),(x,s*y+R*.8,z-r*.4)],r*.4); continue
        ball(kit.mat('#ffffff',.2),R,(x-r*.25,s*y,z+r*.6),(.75,1,1.12)); ball('#17120f',R*.5,(x+R*.62,s*(y*.93),z+r*.62),(.5,1,1.15)); ball(kit.mat('#ffffff',.1,glow=.6),R*.15,(x+R*.86,s*y*.93-R*.12,z+r*.62+R*.24))
def light(sc):
    bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,.95,.86,1); bg.inputs[1].default_value=.72
    s=[o for o in bpy.data.objects if o.type=='LIGHT']; s[0].data.energy=2.75; s[0].data.color=(1,.93,.78); s[0].data.angle=.35; s[1].data.energy=.55; s[1].data.color=(1,.9,.8)
def patch():
    f=lambda c,rough=.42,metal=0.,glow=0.,coat=.25,sss=0.,noise=0.,alpha=1.: paint(c,max(rough,.4) if not metal else rough,metal,glow,0,sss,noise,alpha)
    kit.mat=f; kit.M=lambda c:c if isinstance(c,bpy.types.Material) else f(c)
    for mod in list(sys.modules.values()):
        if getattr(mod,'__name__','') in('plants','animals','village','__main__'): mod.mat=f
```

Folosire într-o scenă de test:

```python
from pictat import *
import plants, animals
sc = setup(96); patch(); light(sc); animals.eyes = bigeyes
ground(); tufts(420, (-7, 7, -6, 8))
P = wheat_protos(); wheat_field(P, -.06, -.06, .86, 2.86, dens=520)
leafy((-4.6, 1.0, .95), .62, ('#3f8420', '#5ea52a', '#86c236', '#b2dc50'))
# pământ arat: '#b8713a' și '#96552a' în loc de '#94623d' și '#7d5033'
```
