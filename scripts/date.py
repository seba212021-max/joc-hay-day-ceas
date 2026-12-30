#!/usr/bin/env python3
"""Scrie fișierele JSON ale jocului. Conținutul și echilibrul sunt proprii: prețurile și XP-ul ies din timp, efort și ingrediente."""
import json, os
R = os.path.join(os.path.dirname(__file__), '..', 'Packages/Ferma/Sources/FarmCore/Resources')
M, H = 60, 3600
items, src = {}, {}
def item(i, name, kind, level, price, xp=0): items[i] = dict(id=i, name=name, kind=kind, level=level, price=max(1, round(price)), xp=max(0, round(xp)))
def worth(sec, k): return k * (sec / 60) ** .62         # valoarea timpului de așteptare

# ---- culturi: (id, nume, nivel, secunde)
crops = []
for i, n, l, s in [('grau', 'Grâu', 1, 2*M), ('porumb', 'Porumb', 2, 6*M), ('morcov', 'Morcov', 4, 12*M), ('floarea', 'Floarea-soarelui', 5, 20*M), ('sfecla', 'Sfeclă de zahăr', 7, 35*M),
                   ('levantica', 'Levănțică', 12, 100*M), ('dovleac', 'Dovleac', 15, 150*M), ('cartof', 'Cartof', 18, 200*M), ('ardei', 'Ardei iute', 22, 260*M), ('rosie', 'Roșie', 26, 330*M), ('capsuna', 'Căpșună', 31, 420*M)]:
    p = .55 + worth(s, .33); item(i, n, 'cultura', l, p, .6 + worth(s, .22)); crops.append(dict(item=i, level=l, seconds=s, xp=items[i]['xp']))
# ---- pomi și tufe
trees = []
for i, sp, n, spn, l, s, cost, yld, times in [('mar', 'pom_mar', 'Măr', 'Măr bătrânesc', 13, 9*H, 140, 3, 5), ('zmeura', 'tufa_zmeura', 'Zmeură', 'Tufă de zmeură', 17, 7*H, 180, 3, 5), ('cireasa', 'pom_cires', 'Cireașă', 'Cireș', 24, 14*H, 320, 3, 6)]:
    item(i, n, 'fruct', l, 5 + worth(s, .22), 3 + worth(s, .1)); trees.append(dict(id=sp, name=spn, item=i, level=l, seconds=s, cost=cost, fruits=yld, harvests=times, xp=items[i]['xp']))
# ---- animale
animals = []
for a, n, l, prod, pn, s, cap, cost, feed, fn, ing, fs, w, h in [
    ('gaina', 'Găină', 1, 'ou', 'Ou', 20*M, 6, 12, 'hrana_gaini', 'Grăunțe', dict(grau=1, porumb=1), 4*M, 3, 3),
    ('vaca', 'Vacă', 6, 'lapte', 'Lapte', 55*M, 4, 70, 'hrana_vaci', 'Fân cu semințe', dict(porumb=2, floarea=1), 9*M, 4, 3),
    ('porc', 'Porc', 10, 'sunca', 'Șuncă', 210*M, 4, 160, 'hrana_porci', 'Lături', dict(morcov=2, porumb=1), 15*M, 4, 3),
    ('oaie', 'Oaie', 15, 'lana', 'Lână', 300*M, 4, 260, 'hrana_oi', 'Otavă', dict(grau=3, sfecla=1), 22*M, 4, 3),
    ('capra', 'Capră', 28, 'lapte_capra', 'Lapte de capră', 7*H, 4, 480, 'hrana_capre', 'Frunzar', dict(morcov=2, grau=1, cartof=1), 30*M, 4, 3)]:
    fp = sum(items[k]['price'] * v for k, v in ing.items()) / 3
    item(feed, fn, 'hrana', max(3, l) if a != 'gaina' else 2, fp * 1.3 + 1, 1); item(prod, pn, 'animal', l, fp + 2 + worth(s, .6), 1.2 + worth(s, .33))
    animals.append(dict(id=a, name=n, level=l, product=prod, seconds=s, capacity=cap, cost=cost, feed=feed, xp=items[prod]['xp'], w=w, h=h))
    src[feed] = ('moara', fs, ing, 3)
# ---- clădiri de producție
B = [('cuptor', 'Cuptor de lut', 1, 25, 30), ('moara', 'Moară de vânt', 3, 40, 60), ('laptarie', 'Lăptărie', 6, 220, 15*M), ('zaharie', 'Fierbătoare de zahăr', 7, 480, 30*M), ('floricele', 'Căruță cu floricele', 8, 800, 45*M),
     ('gratar', 'Vatră cu grătar', 9, 1200, H), ('placintarie', 'Plăcintărie', 12, 2600, 3*H), ('presa', 'Presă de suc', 13, 3400, 4*H), ('razboi', 'Război de țesut', 15, 3300, 5*H), ('cazan', 'Cazan de dulceață', 17, 4200, 6*H),
     ('cofetarie', 'Cofetărie', 20, 6000, 8*H), ('bucatarie', 'Bucătărie de vară', 22, 7400, 9*H), ('topitorie', 'Topitorie', 24, 9000, 10*H), ('croitorie', 'Atelier de port', 27, 11500, 12*H)]
size = dict(topitorie=2)
buildings = [dict(id=i, name=n, level=l, cost=c, buildSeconds=s, slots=3 if i in ('moara', 'cuptor') else 2, maxSlots=8, w=2, h=2) for i, n, l, c, s in B]
# ---- rețete: (produs, nume, nivel, secunde, ingrediente)
P = dict(
 cuptor=[('paine', 'Pâine de casă', 1, 5*M, 'grau3'), ('turta', 'Turtă de mălai', 5, 20*M, 'porumb2 ou1'), ('covrigi', 'Covrigi cu semințe', 8, 25*M, 'grau2 floarea1'), ('colac', 'Colac împletit', 10, 55*M, 'grau3 ou2 zahar_brun1'), ('paine_cartofi', 'Pâine cu cartofi', 18, 50*M, 'grau2 cartof2'), ('lipie', 'Lipie cu roșii', 26, 80*M, 'grau2 rosie1 branza1')],
 laptarie=[('smantana', 'Smântână', 6, 15*M, 'lapte1'), ('unt', 'Unt', 9, 30*M, 'lapte2'), ('branza', 'Brânză', 11, 60*M, 'lapte3'), ('telemea', 'Telemea de capră', 28, 2*H, 'lapte_capra3'), ('branza_iute', 'Brânză cu ardei', 29, 150*M, 'lapte_capra2 ardei1'), ('iaurt', 'Iaurt cu căpșuni', 31, 90*M, 'lapte2 capsuna2')],
 zaharie=[('zahar_brun', 'Zahăr brun', 7, 18*M, 'sfecla1'), ('zahar_alb', 'Zahăr alb', 13, 40*M, 'sfecla2'), ('sirop', 'Sirop de levănțică', 14, 60*M, 'levantica2 zahar_brun1')],
 floricele=[('pop_simplu', 'Floricele', 8, 20*M, 'porumb2'), ('seminte', 'Semințe prăjite', 9, 20*M, 'floarea3'), ('pop_unt', 'Floricele cu unt', 11, 45*M, 'porumb2 unt1'), ('pop_caramel', 'Floricele cu caramel', 14, 60*M, 'porumb2 zahar_brun1'), ('pop_iute', 'Floricele iuți', 23, 60*M, 'porumb2 ardei1')],
 gratar=[('clatite', 'Clătite', 9, 30*M, 'ou2 lapte1 grau1'), ('jumari', 'Ouă cu șuncă', 10, 45*M, 'ou3 sunca1'), ('cartofi_copti', 'Cartofi copți', 19, 50*M, 'cartof3 unt1'), ('frigarui', 'Frigărui', 26, 90*M, 'sunca2 ardei1 rosie1'), ('pastrav', 'Păstrăv pe vatră', 27, 70*M, 'peste2 unt1')],
 placintarie=[('pl_morcov', 'Plăcintă cu morcovi', 12, 60*M, 'morcov3 grau2 ou1'), ('pl_dovleac', 'Plăcintă cu dovleac', 15, 100*M, 'dovleac2 grau2 zahar_brun1'), ('pl_mere', 'Plăcintă cu mere', 16, 110*M, 'mar3 grau2 unt1'), ('pl_branza', 'Poale-n brâu', 17, 95*M, 'branza2 grau2 ou1'), ('pl_sunca', 'Merdenea cu șuncă', 19, 110*M, 'sunca2 grau2 smantana1'), ('tarta', 'Tartă cu zmeură', 21, 2*H, 'zmeura3 grau2 smantana1'), ('pl_cirese', 'Plăcintă cu cireșe', 25, 140*M, 'cireasa3 grau2 zahar_alb1')],
 presa=[('ulei', 'Ulei presat', 13, 30*M, 'floarea3'), ('suc_mere', 'Suc de mere', 13, 40*M, 'mar3'), ('suc_morcov', 'Suc de morcovi', 14, 40*M, 'morcov3 mar1'), ('suc_cirese', 'Suc de cireșe', 25, 60*M, 'cireasa3'), ('suc_rosii', 'Suc de roșii', 27, 60*M, 'rosie3')],
 razboi=[('fular', 'Fular de lână', 15, 90*M, 'lana2'), ('pulover', 'Pulover cu romburi', 16, 150*M, 'lana3 levantica1'), ('caciula', 'Căciulă mov', 18, 95*M, 'lana2 levantica1'), ('covor', 'Covor vărgat', 24, 4*H, 'lana4 sfecla2')],
 cazan=[('gem_zmeura', 'Gem de zmeură', 17, 90*M, 'zmeura3 zahar_alb1'), ('dulc_dovleac', 'Dulceață de dovleac', 19, 100*M, 'dovleac2 zahar_alb1'), ('dulc_cirese', 'Dulceață de cireșe', 24, 2*H, 'cireasa3 zahar_alb1'), ('gem_capsuni', 'Gem de căpșuni', 32, 2*H, 'capsuna3 zahar_alb1')],
 cofetarie=[('tort_morcov', 'Tort de morcovi', 20, 2*H, 'morcov3 ou2 zahar_alb1 smantana1'), ('papanasi', 'Papanași', 21, 2*H, 'branza2 smantana1 gem_zmeura1'), ('cozonac', 'Cozonac', 23, 3*H, 'grau3 ou2 lapte1 zahar_alb1'), ('tort_levantica', 'Tort cu levănțică', 25, 160*M, 'levantica2 unt1 ou2'), ('inghetata', 'Înghețată de capră', 30, 2*H, 'lapte_capra2 zmeura2 zahar_alb1'), ('tort_capsuni', 'Tort cu căpșuni', 33, 3*H, 'capsuna3 smantana2 zahar_alb1'), ('tort_nunta', 'Tort de nuntă', 43, 6*H, 'zmeura3 capsuna3 smantana2 sirop1')],
 bucatarie=[('supa_dovleac', 'Supă de dovleac', 22, 60*M, 'dovleac2 smantana1'), ('ciorba', 'Ciorbă de cartofi', 22, 70*M, 'cartof2 morcov1 smantana1'), ('bulz', 'Bulz', 23, 60*M, 'porumb3 branza1 unt1'), ('bors', 'Borș de sfeclă', 24, 80*M, 'sfecla3 cartof1 smantana1'), ('tocanita', 'Tocăniță', 25, 2*H, 'cartof2 ardei1 sunca1'), ('zacusca', 'Zacuscă', 28, 3*H, 'ardei2 rosie2 ulei1'), ('ciorba_peste', 'Ciorbă de pește', 30, 100*M, 'peste2 rosie1 ardei1'), ('saramura', 'Saramură de păstrăv', 39, 2*H, 'peste3 ardei1 rosie2')],
 topitorie=[('ling_argint', 'Lingou de argint', 24, 6*H, 'min_argint3'), ('ling_aur', 'Lingou de aur', 26, 9*H, 'min_aur3'), ('ling_platina', 'Lingou de platină', 29, 12*H, 'min_platina3'), ('talanga', 'Talangă', 25, 2*H, 'ling_argint1 lana1')],
 croitorie=[('saculet', 'Săculeț parfumat', 27, 90*M, 'lana1 levantica3'), ('papusa', 'Păpușă de paie', 28, 60*M, 'grau4 lana1'), ('ie', 'Ie brodată', 30, 4*H, 'lana3 levantica2 ling_aur1'), ('sapun', 'Săpun de capră', 31, 100*M, 'lapte_capra2 levantica1'), ('coronita', 'Cunună de sărbătoare', 34, 2*H, 'floarea3 levantica1 ling_argint1'), ('costum', 'Costum de horă', 45, 6*H, 'ie1 lana3 ling_argint1')])
item('peste', 'Păstrăv', 'animal', 27, 34, 14)
for i, n, l, p in [('min_argint', 'Minereu de argint', 24, 26), ('min_aur', 'Minereu de aur', 24, 38), ('min_platina', 'Minereu de platină', 24, 52)]: item(i, n, 'minereu', l, p, 5)
import re
todo = []
for b, rs in P.items():
    for i, n, l, s, ing in rs: d = {m[0]: int(m[1]) for m in re.findall(r'([a-z_]+)(\d)', ing)}; src[i] = (b, s, d, 1); todo.append((i, n, l, s, d))
while todo:
    left = []
    for i, n, l, s, d in todo:
        if any(k not in items for k in d): left.append((i, n, l, s, d)); continue
        c = sum(items[k]['price'] * v for k, v in d.items()); item(i, n, 'produs', l, c * 1.18 + 1 + worth(s, .62), sum(items[k]['xp'] * v for k, v in d.items()) * .45 + 1 + worth(s, .3))
    assert len(left) < len(todo), left; todo = left
recipes = [dict(item=i, building=b, level=items[i]['level'], seconds=s, needs=d, count=c, xp=items[i]['xp'] if c == 1 else 1) for i, (b, s, d, c) in src.items()]
# ---- materiale și unelte
for i, n, p in [('tigla', 'Țiglă', 60), ('caramida', 'Cărămidă', 60), ('sfoara', 'Sfoară', 60), ('scandura', 'Scândură', 60), ('balama', 'Balama', 60), ('vopsea', 'Vopsea', 60), ('hrisov', 'Hrisov', 80), ('tarus', 'Țăruș', 80), ('franghie', 'Frânghie', 80)]: item(i, n, 'material', 1, p)
for i, n, p in [('topor', 'Topor', 30), ('ferastrau', 'Ferăstrău', 30), ('tarnacop', 'Târnăcop', 40), ('galeata', 'Găleată', 45), ('lopata', 'Lopată', 30), ('dinamita', 'Dinamită', 60), ('butoi', 'Butoi cu praf', 110), ('momeala', 'Momeală', 12)]: item(i, n, 'unealta', 1, p)

# ---- niveluri
need, tot = [0], 0
for n in range(1, 50): tot += round(9 * n ** 1.72 + 5 + max(0, n - 12) ** 2.35 * 1.6 + max(0, n - 30) ** 2.6 * 6); need.append(tot)
def ramp(pts, n):
    v = 0
    for l, k in pts: v = k if n >= l else v
    return v
levels = dict(xp=need, plots=[ramp([(1, 6), (3, 9), (5, 12), (8, 15), (11, 18), (14, 21), (18, 24), (22, 27), (26, 30), (31, 33), (36, 36), (42, 40)], n) for n in range(1, 51)],
    orders=[ramp([(1, 0), (4, 2), (6, 3), (8, 4), (11, 5), (15, 6), (20, 7), (26, 8), (32, 9)], n) for n in range(1, 51)],
    pens=[ramp([(1, 1), (12, 2), (25, 3), (38, 4)], n) for n in range(1, 51)])
features = dict(camion=4, taraba=6, ziar=6, vizitatori=5, roata=5, cufere=6, extindere=6, realizari=3, editare=3, decoratiuni=8, prietenos=10, ajutor=14, barca=16, intrecere=19, mina=23, pescuit=27, oras=34)
rules = dict(startCoins=60, startGems=12, storage=50, storageStep=25, seedPriceFactor=4, topFactor=3.6, siloMaterials=['tigla', 'caramida', 'sfoara'], barnMaterials=['scandura', 'balama', 'vopsea'], landMaterials=['hrisov', 'tarus', 'franghie'],
    dropHarvest=.035, dropAnimal=.06, dropTruck=.16, dropBoat=.6, gemSeconds=240, masteryHours=[12, 60, 200], tutorialSpeed=.1, adSeconds=1800, newspaperSeconds=240, visitorSeconds=540, boatSeconds=57600, boatRest=10800, helperRest=7200, chestSeconds=10800,
    startItems=dict(grau=4, porumb=4, hrana_gaini=6, topor=2), features=features)
# ---- terenul: blocuri de 5×5 celule; `need` = câte bucăți din fiecare material de pământ
zones = [dict(id=f'{x}_{y}', x=x * 5, y=y * 5, w=5, h=5, level=l, need=n, coins=c, name=nm) for x, y, l, n, c, nm in [
    (3, 3, 1, 0, 0, 'Curtea veche'), (4, 3, 1, 0, 0, 'Ograda'), (3, 4, 1, 0, 0, 'Lunca'), (4, 4, 1, 0, 0, 'La poartă'), (3, 2, 6, 1, 150, 'Livada pustie'), (2, 3, 8, 1, 300, 'Poiana cu ghinde'), (4, 2, 11, 2, 700, 'Tăpșanul'), (2, 4, 14, 2, 1200, 'Malul lacului'),
    (2, 2, 17, 3, 2200, 'Dâmbul'), (3, 5, 20, 3, 3500, 'Fâneața'), (4, 5, 23, 4, 5200, 'Zăvoiul'), (3, 1, 27, 4, 7500, 'Sub stâncă'), (2, 1, 31, 5, 10500, 'Fântâna mică'), (1, 2, 35, 6, 14500, 'La gară'), (4, 6, 40, 7, 20000, 'Vadul')]]
obstacles = []
import random
rnd = random.Random(7)
for z in zones[4:]:
    cells = rnd.sample([(i, j) for i in range(5) for j in range(5)], 9)
    for k, (i, j) in enumerate(cells): t = ['copac', 'copac', 'piatra', 'tufis', 'copac', 'tufis', 'balta', 'piatra', 'copac'][k]; obstacles.append(dict(x=z['x'] + i, y=z['y'] + j, kind=t, zone=z['id']))
obstacleKinds = dict(copac=dict(name='Copac', tool='topor', xp=6), tufis=dict(name='Tufiș', tool='topor', xp=4), piatra=dict(name='Bolovan', tool='tarnacop', xp=9), balta=dict(name='Baltă', tool='galeata', xp=9))
start = [dict(kind='casa', x=15, y=15), dict(kind='hambar', x=21, y=15), dict(kind='siloz', x=18, y=15), dict(kind='tarc:gaina', x=15, y=20)] + [dict(kind='camp', x=19 + i, y=21 + j) for j in range(2) for i in range(3)] + [dict(kind='cladire:cuptor', x=19, y=18)]
sizes = dict(casa=[3, 3], hambar=[3, 3], siloz=[2, 2], camp=[1, 1], pom=[1, 1])
# ---- decor, prieteni
decor = [dict(id=i, name=n, level=l, coins=c, coupons=k, w=1, h=1) for i, n, l, c, k in [('d_flori', 'Strat de flori', 8, 60, 0), ('d_gard', 'Gard de nuiele', 8, 25, 0), ('d_felinar', 'Felinar', 9, 140, 0), ('d_banca', 'Bancă pictată', 10, 180, 0), ('d_fantana', 'Fântână cu cumpănă', 12, 600, 0), ('d_sperietoare', 'Sperietoare', 11, 0, 6), ('d_capita', 'Căpiță de fân', 13, 260, 0), ('d_stupi', 'Stupi vopsiți', 16, 0, 12), ('d_troita', 'Pridvor cu mușcate', 18, 900, 0), ('d_morisca', 'Morișcă', 20, 0, 18), ('d_iaz', 'Iaz cu nuferi', 24, 2400, 0), ('d_foisor', 'Foișor', 44, 9000, 0), ('d_ceas', 'Ceas de flori', 46, 0, 60), ('d_havuz', 'Fântână arteziană', 47, 16000, 0), ('d_carusel', 'Călușei', 48, 0, 80), ('d_balon', 'Balon cu aer cald', 49, 30000, 0), ('d_statuie', 'Cocoșul de aur', 50, 0, 90)]]
pets = [dict(id=i, name=n, level=l, coupons=k, seconds=s, xp=x) for i, n, l, k, s, x in [('p_arici', 'Ariciul Țepi', 10, 10, 6*H, 25), ('p_motan', 'Motanul Ghindă', 15, 22, 8*H, 45), ('p_catel', 'Cățelul Bujor', 22, 40, 10*H, 80), ('p_magar', 'Măgărușul Pufi', 32, 70, 12*H, 140)]]
# ---- satul
town = [dict(id=i, name=n, level=l, coins=c, seconds=s, goods=g, seats=st) for i, n, l, c, s, g, st in [('bacanie', 'Băcănie', 34, 9000, 40*M, ['paine', 'unt', 'ulei', 'zahar_alb', 'branza', 'suc_mere'], 3), ('ceainarie', 'Ceainărie', 35, 14000, 60*M, ['sirop', 'covrigi', 'tarta', 'gem_zmeura', 'cozonac', 'pl_mere'], 3), ('pensiune', 'Pensiune', 37, 21000, 3*H, ['clatite', 'jumari', 'ciorba', 'bulz', 'pulover', 'sapun'], 3), ('teatru', 'Teatru de păpuși', 41, 30000, 2*H, ['pop_simplu', 'pop_caramel', 'papusa', 'inghetata', 'suc_cirese', 'coronita'], 4)]]
people = [dict(id=i, name=n) for i, n in [('ruja', 'Mătușa Ruja'), ('toader', 'Badea Toader'), ('lica', 'Lică pescarul'), ('anca', 'Anca de la gară'), ('miron', 'Nea Miron'), ('sora', 'Sora Ilinca')]]
villages = ['Valea Ghindei', 'Dealu Mare', 'Izvoru Rece', 'Poiana Lungă']
# ---- realizări: contor, praguri
ach = [dict(id=i, name=n, counter=c, goals=g) for i, n, c, g in [('a_secer', 'Mână iute', 'recoltat', [50, 600, 5000]), ('a_hrana', 'Prieten cu animalele', 'colectat', [20, 300, 2500]), ('a_bucatar', 'Hărnicie', 'produs', [15, 250, 2000]), ('a_camion', 'La drum', 'livrat', [5, 80, 600]), ('a_taraba', 'Negustor', 'vandut', [5, 100, 900]), ('a_vecin', 'Vorbă bună', 'servit', [5, 60, 400]), ('a_barca', 'Pânze sus', 'barci', [1, 15, 80]), ('a_teren', 'Hotar larg', 'zone', [1, 5, 11]), ('a_mina', 'Miner', 'minerit', [5, 60, 400]), ('a_peste', 'Undiță', 'pescuit', [3, 40, 250]), ('a_sat', 'Gazdă', 'oaspeti', [3, 50, 300]), ('a_curat', 'Curățenie', 'curatat', [3, 30, 90]), ('a_bani', 'Pungă plină', 'castigat', [500, 20000, 400000]), ('a_stele', 'Meșter', 'stele', [1, 12, 40])]]
def w(f, d): json.dump(d, open(os.path.join(R, f), 'w'), ensure_ascii=False, indent=1, sort_keys=False)
os.makedirs(R, exist_ok=True)
w('produse.json', list(items.values())); w('culturi.json', crops); w('pomi.json', trees); w('animale.json', animals); w('cladiri.json', buildings); w('retete.json', recipes); w('niveluri.json', levels); w('reguli.json', rules)
w('teren.json', dict(zones=zones, obstacles=obstacles, obstacleKinds=obstacleKinds, start=start, sizes=sizes)); w('decor.json', dict(decor=decor, pets=pets)); w('sat.json', dict(services=town, people=people, villages=villages)); w('realizari.json', ach)
goods = [i for i in items.values() if i['kind'] == 'produs']; use = {}
for r in recipes:
    for k in r['needs']: use[k] = use.get(k, 0) + 1
print(len(goods), 'produse;', 'prea puțin folosite:', [k for k, v in items.items() if v['kind'] in ('cultura', 'animal', 'fruct') and use.get(k, 0) < 3])
unlock = {l: [] for l in range(1, 51)}
for i in items.values():
    if i['kind'] not in ('material', 'unealta'): unlock[i['level']].append(i['id'])
for b in buildings + animals + trees + zones + decor + pets + town: unlock[b['level']].append(b['id'])
for k, v in features.items(): unlock[v].append(k)
for l in range(2, 51):
    if levels['plots'][l-1] > levels['plots'][l-2]: unlock[l].append('parcele')
    if levels['pens'][l-1] > levels['pens'][l-2]: unlock[l].append('tarcuri')
print('niveluri fără noutăți:', [l for l in unlock if not unlock[l]]); print('xp', need[:12], need[20], need[30], need[49]); print({i: (items[i]['price'], items[i]['xp']) for i in ('grau', 'capsuna', 'ou', 'lapte', 'paine', 'papanasi', 'ie', 'zacusca')})
