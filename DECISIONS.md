# Decizii

## Grafică (din 30 decembrie 2026, după `STIL.md`)
- Toate obiectele, solul și culturile sunt modelate din cod (`ArtPipeline/`), randate cu Blender Cycles și exportate ca imagini. Nu se folosesc modele, texturi sau capturi din alte jocuri.
- `kit.py`: material pictat unic (variație de nuanță, muchii deschise, umbră caldă în îmbinări, fibră de lemn), lumină caldă de după-amiază, instanțe prin noduri geometrice, ca un lan să aibă mii de fire fără să coste timp.
- `teren.py`: iarba, drumul și pământul se pictează într-o singură textură, fără repetiție. Firele iau culoarea și lumina solului de sub ele și nu fac umbră unul altuia; altfel iarba „furnică” la mărimea de pe ceas.
- `lanuri.py`, `fapturi.py`, `gospodarie.py`: culturi, animale și clădiri în stilul nou. `proba.py`: scena de probă. `masoara.py`: cifrele din `STIL.md`, secțiunea 2.
- `sat.py`, `cladiri.py`, `icons.py`, `semne.py`: obiectele de lângă drum, clădirile, icoanele. `harta.py` compune terenul din piese randate o singură dată. `iconita.py` face iconița aplicației.
- Umbra fiecărui obiect este un sprite separat, la jumătate de rezoluție. Fumul, aburul și scânteile nu sunt desenate în clădiri: apar în joc doar cât clădirea lucrează.
- Animalele au 40 de cadre: câte 8 pentru repaus, gata, mănâncă, merge și fericit.

## Jocul de pe ceas
- `FermaRootView(onExit:demo:link:)` este singurul punct de intrare. La ieșire se opresc scena, sunetul, temporizatoarele și se scrie salvarea. Fermele demonstrative stau într-un dosar temporar și nu ating salvarea.
- Scena SpriteKit doar desenează. Regulile sunt în `FarmCore`, care nu știe nimic despre ecran și rulează și pe Linux.
- Paginile de atlas se încarcă la prima folosire. Icoanele din meniuri se decupează în imagini mici, ca să nu țină în memorie o pagină întreagă în plus.
- Ce iese din cadru este scos din scenă, nu doar ascuns. Cât este deschis un meniu, scena stă pe loc.
- Calitatea scade singură dacă jocul stă 2 secunde sub 58 FPS: mai puține particule, fără fluturi, nori și vânt. Revine după 45 de secunde bune, de cel mult trei ori.
- Coroana trece prin trei trepte de zoom, cu alunecare între ele. Zoom-ul continuu ar fi lăsat sprite-urile la scări la care se văd neclar.
- `ignoresSiblingOrder` nu poate fi setat prin `SpriteView` pe watchOS; ordinea se ține prin `zPosition`, iar desenele care stau împreună sunt pe aceeași pagină de atlas.
- Atlasul este împărțit după ordinea de desenare, nu după temă: umbrele, solul, plantele, copacii și decorul pe o pagină, animalele cu gardurile lor pe alta. Fiecare schimbare de pagină costă o desenare.
- Butonul de închidere stă în stânga jos. În fâșia de sus, lângă ceasul sistemului, testele au arătat că atingerile nu ajung la joc. Refuzul unei comenzi este crem, ca să nu se confunde cu închiderea.
- Meniurile au cel mult două niveluri: harta, meniul, foaia lui.
- Testul de 3 minute rulează pe cea mai încărcată fermă demonstrativă, cu jocul automat pornit și camera în mișcare.
- `WCSession` este folosit doar de aplicațiile gazdă (`Apps/Shared/Bridge.swift`), prin protocoalele `FermaLink` și `FermaWatchLink`. Așa, mai multe jocuri pot împărți aceeași sesiune. Mesajele au cheia `ferma`.
- La ieșirea din joc, ceasul trimite o copie a fermei la telefon; telefonul păstrează ultimele 3. Importul se confirmă pe ceas.
- Notificările se cer abia după tutorial. Cel mult una la 30 de minute, grupate, în afara orelor de liniște. Se șterg doar cele cu prefixul `ferma.`.
- Satele din întrecere și fermierii din ziar sunt simulați local. Jocul nu folosește internetul.

- Scena ține sesiunea cu o legătură tare: SpriteKit mai poate cere un cadru după ieșire, iar o legătură `unowned` ar fi închis aplicația.
- `Apps/Colectie` are identificator propriu, dar rulează doar în simulator. În IPA intră tot numai cele două identificatoare fixe.
- Memoria la intrări repetate se măsoară fără atingeri simulate: unealta de test ține ea însăși date despre ecran și o face să pară că jocul pierde memorie.

## Reguli de joc
- O clădire ține cel mult 9 produse gata; apoi cere să fie golită. Fără limită, simularea de 60 de zile strângea mii de produse nefolosite.
- Bundle ID-uri fixe: `ro.fermadebuzunar.joc` și `ro.fermadebuzunar.joc.watchkitapp`. Nu se schimbă niciodată, fiindcă s-ar pierde salvarea.

## Versiuni
- Prima versiune publicată este `0.9.0`. Devine `1.0.0` abia după ce trec testele din `TESTE-ACASA.md` pe ceasul real.
- O versiune se publică numai dacă trec toate verificările, inclusiv jocul automat de 30 de minute.
- Scriptul pentru Mac compilează codul ultimei versiuni publicate, nu o ramură în lucru.

## Limba
- La cererea din 30 decembrie 2026, tot textul jocului este în engleză, pe ceas și pe iPhone. Cererea are prioritate față de `SPEC.md`, care cerea română.
- S-au schimbat doar textele. Identificatoarele, regulile, desenele și dosarul salvării sunt aceleași, deci o fermă începută în română continuă.
- Copiile de pe iPhone se ordonează după dată, fiindcă prefixul numelui de fișier s-a schimbat din „Ferma” în „Farm”.
