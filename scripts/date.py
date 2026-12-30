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
for i, n, l, s in [('grau', 'Wheat', 1, 2*M), ('porumb', 'Corn', 2, 6*M), ('morcov', 'Carrot', 4, 12*M), ('floarea', 'Sunflower', 5, 20*M), ('sfecla', 'Sugar Beet', 7, 35*M),
                   ('levantica', 'Lavender', 12, 100*M), ('dovleac', 'Pumpkin', 15, 150*M), ('cartof', 'Potato', 18, 200*M), ('ardei', 'Hot Pepper', 22, 260*M), ('rosie', 'Tomato', 26, 330*M), ('capsuna', 'Strawberry', 31, 420*M)]:
    p = .55 + worth(s, .33); item(i, n, 'cultura', l, p, .6 + worth(s, .22)); crops.append(dict(item=i, level=l, seconds=s, xp=items[i]['xp']))
# ---- pomi și tufe
trees = []
for i, sp, n, spn, l, s, cost, yld, times in [('mar', 'pom_mar', 'Apple', 'Old Apple Tree', 13, 9*H, 140, 3, 5), ('zmeura', 'tufa_zmeura', 'Raspberry', 'Raspberry Bush', 17, 7*H, 180, 3, 5), ('cireasa', 'pom_cires', 'Cherry', 'Cherry Tree', 24, 14*H, 320, 3, 6)]:
    item(i, n, 'fruct', l, 5 + worth(s, .22), 3 + worth(s, .1)); trees.append(dict(id=sp, name=spn, item=i, level=l, seconds=s, cost=cost, fruits=yld, harvests=times, xp=items[i]['xp']))
# ---- animale
animals = []
for a, n, l, prod, pn, s, cap, cost, feed, fn, ing, fs, w, h in [
    ('gaina', 'Chicken', 1, 'ou', 'Egg', 20*M, 6, 12, 'hrana_gaini', 'Grain Mix', dict(grau=1, porumb=1), 4*M, 3, 3),
    ('vaca', 'Cow', 6, 'lapte', 'Milk', 55*M, 4, 70, 'hrana_vaci', 'Seeded Hay', dict(porumb=2, floarea=1), 9*M, 4, 3),
    ('porc', 'Pig', 10, 'sunca', 'Ham', 210*M, 4, 160, 'hrana_porci', 'Pig Mash', dict(morcov=2, porumb=1), 15*M, 4, 3),
    ('oaie', 'Sheep', 15, 'lana', 'Wool', 300*M, 4, 260, 'hrana_oi', 'Meadow Hay', dict(grau=3, sfecla=1), 22*M, 4, 3),
    ('capra', 'Goat', 28, 'lapte_capra', 'Goat Milk', 7*H, 4, 480, 'hrana_capre', 'Leafy Hay', dict(morcov=2, grau=1, cartof=1), 30*M, 4, 3)]:
    fp = sum(items[k]['price'] * v for k, v in ing.items()) / 3
    item(feed, fn, 'hrana', max(3, l) if a != 'gaina' else 2, fp * 1.3 + 1, 1); item(prod, pn, 'animal', l, fp + 2 + worth(s, .6), 1.2 + worth(s, .33))
    animals.append(dict(id=a, name=n, level=l, product=prod, seconds=s, capacity=cap, cost=cost, feed=feed, xp=items[prod]['xp'], w=w, h=h))
    src[feed] = ('moara', fs, ing, 3)
# ---- clădiri de producție
B = [('cuptor', 'Clay Oven', 1, 25, 30), ('moara', 'Windmill', 3, 40, 60), ('laptarie', 'Creamery', 6, 220, 15*M), ('zaharie', 'Sugar Boiler', 7, 480, 30*M), ('floricele', 'Popcorn Cart', 8, 800, 45*M),
     ('gratar', 'Grill Hearth', 9, 1200, H), ('placintarie', 'Pie House', 12, 2600, 3*H), ('presa', 'Juice Press', 13, 3400, 4*H), ('razboi', 'Weaving Loom', 15, 3300, 5*H), ('cazan', 'Jam Cauldron', 17, 4200, 6*H),
     ('cofetarie', 'Pastry Shop', 20, 6000, 8*H), ('bucatarie', 'Summer Kitchen', 22, 7400, 9*H), ('topitorie', 'Smeltery', 24, 9000, 10*H), ('croitorie', 'Folk Tailor', 27, 11500, 12*H)]
size = dict(topitorie=2)
buildings = [dict(id=i, name=n, level=l, cost=c, buildSeconds=s, slots=3 if i in ('moara', 'cuptor') else 2, maxSlots=8, w=2, h=2) for i, n, l, c, s in B]
# ---- rețete: (produs, nume, nivel, secunde, ingrediente)
P = dict(
 cuptor=[('paine', 'Homemade Bread', 1, 5*M, 'grau3'), ('turta', 'Cornmeal Loaf', 5, 20*M, 'porumb2 ou1'), ('covrigi', 'Seeded Pretzels', 8, 25*M, 'grau2 floarea1'), ('colac', 'Braided Loaf', 10, 55*M, 'grau3 ou2 zahar_brun1'), ('paine_cartofi', 'Potato Loaf', 18, 50*M, 'grau2 cartof2'), ('lipie', 'Tomato Flatbread', 26, 80*M, 'grau2 rosie1 branza1')],
 laptarie=[('smantana', 'Sour Cream', 6, 15*M, 'lapte1'), ('unt', 'Butter', 9, 30*M, 'lapte2'), ('branza', 'Cheese', 11, 60*M, 'lapte3'), ('telemea', 'Goat Cheese', 28, 2*H, 'lapte_capra3'), ('branza_iute', 'Pepper Cheese', 29, 150*M, 'lapte_capra2 ardei1'), ('iaurt', 'Strawberry Yogurt', 31, 90*M, 'lapte2 capsuna2')],
 zaharie=[('zahar_brun', 'Brown Sugar', 7, 18*M, 'sfecla1'), ('zahar_alb', 'White Sugar', 13, 40*M, 'sfecla2'), ('sirop', 'Lavender Syrup', 14, 60*M, 'levantica2 zahar_brun1')],
 floricele=[('pop_simplu', 'Popcorn', 8, 20*M, 'porumb2'), ('seminte', 'Roasted Seeds', 9, 20*M, 'floarea3'), ('pop_unt', 'Butter Popcorn', 11, 45*M, 'porumb2 unt1'), ('pop_caramel', 'Caramel Popcorn', 14, 60*M, 'porumb2 zahar_brun1'), ('pop_iute', 'Spicy Popcorn', 23, 60*M, 'porumb2 ardei1')],
 gratar=[('clatite', 'Crepes', 9, 30*M, 'ou2 lapte1 grau1'), ('jumari', 'Ham and Eggs', 10, 45*M, 'ou3 sunca1'), ('cartofi_copti', 'Baked Potatoes', 19, 50*M, 'cartof3 unt1'), ('frigarui', 'Meat Skewers', 26, 90*M, 'sunca2 ardei1 rosie1'), ('pastrav', 'Hearth Trout', 27, 70*M, 'peste2 unt1')],
 placintarie=[('pl_morcov', 'Carrot Pie', 12, 60*M, 'morcov3 grau2 ou1'), ('pl_dovleac', 'Pumpkin Pie', 15, 100*M, 'dovleac2 grau2 zahar_brun1'), ('pl_mere', 'Apple Pie', 16, 110*M, 'mar3 grau2 unt1'), ('pl_branza', 'Folded Cheese Pie', 17, 95*M, 'branza2 grau2 ou1'), ('pl_sunca', 'Ham Puff', 19, 110*M, 'sunca2 grau2 smantana1'), ('tarta', 'Raspberry Tart', 21, 2*H, 'zmeura3 grau2 smantana1'), ('pl_cirese', 'Cherry Pie', 25, 140*M, 'cireasa3 grau2 zahar_alb1')],
 presa=[('ulei', 'Pressed Oil', 13, 30*M, 'floarea3'), ('suc_mere', 'Apple Juice', 13, 40*M, 'mar3'), ('suc_morcov', 'Carrot Juice', 14, 40*M, 'morcov3 mar1'), ('suc_cirese', 'Cherry Juice', 25, 60*M, 'cireasa3'), ('suc_rosii', 'Tomato Juice', 27, 60*M, 'rosie3')],
 razboi=[('fular', 'Wool Scarf', 15, 90*M, 'lana2'), ('pulover', 'Diamond Sweater', 16, 150*M, 'lana3 levantica1'), ('caciula', 'Purple Hat', 18, 95*M, 'lana2 levantica1'), ('covor', 'Striped Rug', 24, 4*H, 'lana4 sfecla2')],
 cazan=[('gem_zmeura', 'Raspberry Jam', 17, 90*M, 'zmeura3 zahar_alb1'), ('dulc_dovleac', 'Pumpkin Preserve', 19, 100*M, 'dovleac2 zahar_alb1'), ('dulc_cirese', 'Cherry Preserve', 24, 2*H, 'cireasa3 zahar_alb1'), ('gem_capsuni', 'Strawberry Jam', 32, 2*H, 'capsuna3 zahar_alb1')],
 cofetarie=[('tort_morcov', 'Carrot Cake', 20, 2*H, 'morcov3 ou2 zahar_alb1 smantana1'), ('papanasi', 'Cheese Doughnuts', 21, 2*H, 'branza2 smantana1 gem_zmeura1'), ('cozonac', 'Sweet Walnut Loaf', 23, 3*H, 'grau3 ou2 lapte1 zahar_alb1'), ('tort_levantica', 'Lavender Cake', 25, 160*M, 'levantica2 unt1 ou2'), ('inghetata', 'Goat Ice Cream', 30, 2*H, 'lapte_capra2 zmeura2 zahar_alb1'), ('tort_capsuni', 'Strawberry Cake', 33, 3*H, 'capsuna3 smantana2 zahar_alb1'), ('tort_nunta', 'Wedding Cake', 43, 6*H, 'zmeura3 capsuna3 smantana2 sirop1')],
 bucatarie=[('supa_dovleac', 'Pumpkin Soup', 22, 60*M, 'dovleac2 smantana1'), ('ciorba', 'Potato Soup', 22, 70*M, 'cartof2 morcov1 smantana1'), ('bulz', 'Cheesy Polenta', 23, 60*M, 'porumb3 branza1 unt1'), ('bors', 'Beet Soup', 24, 80*M, 'sfecla3 cartof1 smantana1'), ('tocanita', 'Country Stew', 25, 2*H, 'cartof2 ardei1 sunca1'), ('zacusca', 'Pepper Spread', 28, 3*H, 'ardei2 rosie2 ulei1'), ('ciorba_peste', 'Fish Soup', 30, 100*M, 'peste2 rosie1 ardei1'), ('saramura', 'Brined Trout', 39, 2*H, 'peste3 ardei1 rosie2')],
 topitorie=[('ling_argint', 'Silver Ingot', 24, 6*H, 'min_argint3'), ('ling_aur', 'Gold Ingot', 26, 9*H, 'min_aur3'), ('ling_platina', 'Platinum Ingot', 29, 12*H, 'min_platina3'), ('talanga', 'Cowbell', 25, 2*H, 'ling_argint1 lana1')],
 croitorie=[('saculet', 'Scented Pouch', 27, 90*M, 'lana1 levantica3'), ('papusa', 'Straw Doll', 28, 60*M, 'grau4 lana1'), ('ie', 'Embroidered Blouse', 30, 4*H, 'lana3 levantica2 ling_aur1'), ('sapun', 'Goat Soap', 31, 100*M, 'lapte_capra2 levantica1'), ('coronita', 'Festive Wreath', 34, 2*H, 'floarea3 levantica1 ling_argint1'), ('costum', 'Dance Costume', 45, 6*H, 'ie1 lana3 ling_argint1')])
item('peste', 'Trout', 'animal', 27, 34, 14)
for i, n, l, p in [('min_argint', 'Silver Ore', 24, 26), ('min_aur', 'Gold Ore', 24, 38), ('min_platina', 'Platinum Ore', 24, 52)]: item(i, n, 'minereu', l, p, 5)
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
for i, n, p in [('tigla', 'Roof Tile', 60), ('caramida', 'Brick', 60), ('sfoara', 'Twine', 60), ('scandura', 'Plank', 60), ('balama', 'Hinge', 60), ('vopsea', 'Paint', 60), ('hrisov', 'Land Charter', 80), ('tarus', 'Stake', 80), ('franghie', 'Rope', 80)]: item(i, n, 'material', 1, p)
for i, n, p in [('topor', 'Axe', 30), ('ferastrau', 'Saw', 30), ('tarnacop', 'Pickaxe', 40), ('galeata', 'Bucket', 45), ('lopata', 'Shovel', 30), ('dinamita', 'Dynamite', 60), ('butoi', 'Powder Barrel', 110), ('momeala', 'Bait', 12)]: item(i, n, 'unealta', 1, p)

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
    (3, 3, 1, 0, 0, 'Old Yard'), (4, 3, 1, 0, 0, 'Farmyard'), (3, 4, 1, 0, 0, 'Meadow'), (4, 4, 1, 0, 0, 'By the Gate'), (3, 2, 6, 1, 150, 'Wild Orchard'), (2, 3, 8, 1, 300, 'Acorn Glade'), (4, 2, 11, 2, 700, 'Grassy Slope'), (2, 4, 14, 2, 1200, 'Lakeshore'),
    (2, 2, 17, 3, 2200, 'The Knoll'), (3, 5, 20, 3, 3500, 'Hayfield'), (4, 5, 23, 4, 5200, 'Willow Grove'), (3, 1, 27, 4, 7500, 'Under the Cliff'), (2, 1, 31, 5, 10500, 'Little Well'), (1, 2, 35, 6, 14500, 'By the Station'), (4, 6, 40, 7, 20000, 'The Ford')]]
obstacles = []
import random
rnd = random.Random(7)
for z in zones[4:]:
    cells = rnd.sample([(i, j) for i in range(5) for j in range(5)], 9)
    for k, (i, j) in enumerate(cells): t = ['copac', 'copac', 'piatra', 'tufis', 'copac', 'tufis', 'balta', 'piatra', 'copac'][k]; obstacles.append(dict(x=z['x'] + i, y=z['y'] + j, kind=t, zone=z['id']))
obstacleKinds = dict(copac=dict(name='Tree', tool='topor', xp=6), tufis=dict(name='Bush', tool='topor', xp=4), piatra=dict(name='Boulder', tool='tarnacop', xp=9), balta=dict(name='Puddle', tool='galeata', xp=9))
start = [dict(kind='casa', x=15, y=15), dict(kind='hambar', x=21, y=15), dict(kind='siloz', x=18, y=15), dict(kind='tarc:gaina', x=15, y=20)] + [dict(kind='camp', x=19 + i, y=21 + j) for j in range(2) for i in range(3)] + [dict(kind='cladire:cuptor', x=19, y=18)]
sizes = dict(casa=[3, 3], hambar=[3, 3], siloz=[2, 2], camp=[1, 1], pom=[1, 1])
# ---- decor, prieteni
decor = [dict(id=i, name=n, level=l, coins=c, coupons=k, w=1, h=1) for i, n, l, c, k in [('d_flori', 'Flower Bed', 8, 60, 0), ('d_gard', 'Wicker Fence', 8, 25, 0), ('d_felinar', 'Lantern', 9, 140, 0), ('d_banca', 'Painted Bench', 10, 180, 0), ('d_fantana', 'Sweep Well', 12, 600, 0), ('d_sperietoare', 'Scarecrow', 11, 0, 6), ('d_capita', 'Haystack', 13, 260, 0), ('d_stupi', 'Painted Beehives', 16, 0, 12), ('d_troita', 'Geranium Porch', 18, 900, 0), ('d_morisca', 'Pinwheel', 20, 0, 18), ('d_iaz', 'Lily Pond', 24, 2400, 0), ('d_foisor', 'Gazebo', 44, 9000, 0), ('d_ceas', 'Flower Clock', 46, 0, 60), ('d_havuz', 'Fountain', 47, 16000, 0), ('d_carusel', 'Carousel', 48, 0, 80), ('d_balon', 'Hot Air Balloon', 49, 30000, 0), ('d_statuie', 'Golden Rooster', 50, 0, 90)]]
pets = [dict(id=i, name=n, level=l, coupons=k, seconds=s, xp=x) for i, n, l, k, s, x in [('p_arici', 'Prickles the Hedgehog', 10, 10, 6*H, 25), ('p_motan', 'Acorn the Cat', 15, 22, 8*H, 45), ('p_catel', 'Peony the Puppy', 22, 40, 10*H, 80), ('p_magar', 'Fluffy the Donkey', 32, 70, 12*H, 140)]]
# ---- satul
town = [dict(id=i, name=n, level=l, coins=c, seconds=s, goods=g, seats=st) for i, n, l, c, s, g, st in [('bacanie', 'Grocery', 34, 9000, 40*M, ['paine', 'unt', 'ulei', 'zahar_alb', 'branza', 'suc_mere'], 3), ('ceainarie', 'Tea House', 35, 14000, 60*M, ['sirop', 'covrigi', 'tarta', 'gem_zmeura', 'cozonac', 'pl_mere'], 3), ('pensiune', 'Guesthouse', 37, 21000, 3*H, ['clatite', 'jumari', 'ciorba', 'bulz', 'pulover', 'sapun'], 3), ('teatru', 'Puppet Theater', 41, 30000, 2*H, ['pop_simplu', 'pop_caramel', 'papusa', 'inghetata', 'suc_cirese', 'coronita'], 4)]]
people = [dict(id=i, name=n) for i, n in [('ruja', 'Aunt Ruja'), ('toader', 'Old Toader'), ('lica', 'Lică the Fisherman'), ('anca', 'Station Anca'), ('miron', 'Uncle Miron'), ('sora', 'Sister Ilinca')]]
villages = ['Acorn Valley', 'Big Hill', 'Cold Spring', 'Long Meadow']
# ---- realizări: contor, praguri
ach = [dict(id=i, name=n, counter=c, goals=g) for i, n, c, g in [('a_secer', 'Quick Hands', 'recoltat', [50, 600, 5000]), ('a_hrana', 'Animal Friend', 'colectat', [20, 300, 2500]), ('a_bucatar', 'Hard Worker', 'produs', [15, 250, 2000]), ('a_camion', 'On the Road', 'livrat', [5, 80, 600]), ('a_taraba', 'Trader', 'vandut', [5, 100, 900]), ('a_vecin', 'Kind Word', 'servit', [5, 60, 400]), ('a_barca', 'Sails Up', 'barci', [1, 15, 80]), ('a_teren', 'Wide Borders', 'zone', [1, 5, 11]), ('a_mina', 'Miner', 'minerit', [5, 60, 400]), ('a_peste', 'Angler', 'pescuit', [3, 40, 250]), ('a_sat', 'Good Host', 'oaspeti', [3, 50, 300]), ('a_curat', 'Tidy Up', 'curatat', [3, 30, 90]), ('a_bani', 'Full Purse', 'castigat', [500, 20000, 400000]), ('a_stele', 'Craft Master', 'stele', [1, 12, 40])]]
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
