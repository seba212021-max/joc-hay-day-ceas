"""Verifică dacă toate desenele cerute de cod și de date există în atlas. Iese cu 1 dacă lipsește ceva."""
import json, re, glob, sys, os
R = os.path.join(os.path.dirname(__file__), '..', 'Packages', 'Ferma', 'Sources'); D = lambda n: json.load(open(f'{R}/FarmCore/Resources/{n}.json'))
A = json.load(open(f'{R}/FermaJoc/Resources/Arta/atlas.json'))['sprites']; have = set(A) | {re.sub(r'\.\d+$', '', k) for k in A}
need = {'i_' + i['id'] for i in D('produse')} | {'c_' + b['id'] for b in D('cladiri')} | {'c_schela', 'pale', 'casa', 'hambar', 'siloz', 'camion'}
for c in D('culturi'): need |= {f"{c['item']}_{s}v{v}" for s in range(4) for v in range(3)} | {f"u_{c['item']}_{s}" for s in (1, 2, 3)}
for t in D('pomi'): need |= {f"{t['id']}_{s}" for s in range(4)}
for a in D('animale'): need |= {f"{a['id']}.{k}" for k in range(40)} | {'u_' + a['id']}
d = D('decor'); need |= {x['id'] for x in d['decor'] + d['pets']}; s = D('sat'); need |= {'t_' + x['id'] for x in s['services']} | {f'{q}_{p["id"]}' for p in s['people'] for q in ('om', 'fata')}
need |= {'o_' + k for k in D('teren')['obstacleKinds']} | {f'{n}v{v}' for n in ('sol', 'miriste') for v in range(3)} | {f'baza_{k}' for k in ('1', '2', '3', 'camp', 'tarc3', 'tarc4')}
code = ''.join(open(f).read() for f in glob.glob(f'{R}/FermaJoc/*.swift')); need |= {'i_' + m for m in re.findall(r'"(ui_[a-z]+)"', code)} | set(re.findall(r'"(fx_[a-z]+)"', code)) | {'b_' + t for t in ('galben', 'verde', 'albastru', 'rosu', 'crem', 'gri')} | {'i_ui_secera', 'i_ui_cos'}
need |= set('panou taraba cutie_ziar ponton ponton_rupt mina mina_inchisa indicator barca barca_rupta cufar gard_x gard_y gard_s troaca troaca_goala gara gara_inchisa tren'.split())
names = set(re.findall(r'(?:Pic|Knob)\("([a-z0-9_]+)"', code)) | set(re.findall(r'icon: "([a-z0-9_]+)"', code)) | set(re.findall(r'\("[^"]*", "([a-z0-9_]+)", "[^"]+"\)', code))
need |= {n for n in names if not n.endswith('_') and not any(k + n in have for k in ('i_', 'i_ui_', 'c_', 'fata_', '')) and n + '_2' not in have}   # nume scrise direct în meniuri
miss = sorted(n for n in need if n not in have); print(f'{len(need)} cerute, {len(miss)} lipsă', ' '.join(miss)); sys.exit(1 if miss else 0)
