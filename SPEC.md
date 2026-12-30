# MISIUNE: joc de fermă pentru Apple Watch Series 10, 46 mm

Salvează acest text în repo ca `SPEC.md` înainte de orice altceva. Este sursa de adevăr a proiectului. Recitește-l la începutul fiecărei etape.

## 1. Goalul final

Vreau un joc complet de fermă, cu mecanicile din Hay Day, jucat direct pe Apple Watch-ul meu. Îl pornesc, văd o fermă vie și foarte frumoasă, trag cu degetul peste grâu și îl seceră fluid, hrănesc animalele, pun pâine la cuptor, trimit camionul și închid. Peste 20 de minute ceasul vibrează: ouăle sunt gata.

Trei lucruri definesc succesul, în această ordine:

1. **Merge pe ceasul meu real** și se reînnoiește la 7 zile dintr-un singur buton, fără să pierd progresul.
2. **Arată cât de bine se poate pe acest ecran și ține 60 FPS.** Dacă un efect frumos strică fluiditatea, găsești o variantă precalculată a lui.
3. **Bucla de joc este cea din Hay Day**, completă și echilibrată, adaptată la un ecran de 46 mm. Nu este un demo și nu este un meniu cu liste.

Este un proiect personal, nu merge în App Store. Repo-ul este public, deci mecanicile sunt cele din Hay Day, dar **numele, logo-ul, personajele, grafica, sunetele și textele sunt originale**. Nu descărca și nu redesena asseturi Supercell. Titlu de lucru: „Ferma de Buzunar”. Interfața jocului este în română, cu diacritice.

## 2. Cum lucrezi

- Ia singur deciziile tehnice și notează-le pe scurt în `DECISIONS.md`. Întreabă-mă doar dacă ai nevoie de ceva ce numai eu am: contul, ceasul, un test pe dispozitiv.
- Lucrează pe etape (secțiunea 11). Nu trece mai departe până nu este îndeplinită poarta etapei. După fiecare etapă: commit, push, CI verde, `PROGRESS.md` actualizat.
- Fără cod de umplutură, `TODO`-uri sau butoane care nu fac nimic. O funcție fie merge cap-coadă, fie nu apare încă în joc.
- Verifică API-urile watchOS în documentația Apple și prin compilare, nu din memorie. Multe API-uri de iOS lipsesc pe watchOS.
- Nu declara că ceva merge dacă nu ai verificat. Spune explicit „testat în simulator” sau „netestat pe ceas”.
- Dacă o cerință de aici se dovedește imposibilă, spune-mi dovada și propune cea mai apropiată alternativă. Nu o ocoli în tăcere.

## 3. Dispozitivul și limitele lui

| Element | Valoare |
|---|---|
| Ceas | Apple Watch Series 10, 46 mm |
| Ecran | 416 × 496 px, 326 ppi, OLED; la @2x înseamnă 208 × 248 pt |
| Cip | S10, CPU 64-bit dual-core |
| Control | touch, Digital Crown, haptic |
| Orientare | portret, colțuri foarte rotunjite |

Consecințe obligatorii:

- **Motorul este SpriteKit**, afișat în SwiftUI prin `SpriteView`. SceneKit este depreciat din watchOS 26, RealityKit nu există pe watchOS, iar randarea directă cu Metal nu este o opțiune pentru aplicații watchOS. SwiftUI `Canvas` este recomandat de Apple și îl poți folosi pentru interfață.
- Setează explicit 60 la `preferredFramesPerSecond`. Nu te baza pe valoarea implicită.
- Citește inputul din gesturi SwiftUI (`DragGesture(minimumDistance: 0)`, `digitalCrownRotation`) și convertește punctele în coordonate de scenă. Verifică dacă touch-urile din `SKScene` există pe watchOS înainte să te bazezi pe ele.
- Nimic interactiv în colțurile rotunjite sau sub ora sistemului. Folosește safe area reală.
- Ținta de deployment: cea mai veche versiune watchOS care permite tot ce folosești, cel mult watchOS 26. Întreabă-mă o dată ce versiune am pe ceas și pe iPhone, dar nu te opri din lucru până răspund.

## 4. Arhitectura

- `FarmCore`: pachet Swift pur, fără UI, fără SpriteKit. Conține toate regulile, economia, timerele, comenzile și salvarea. Trebuie să treacă `swift test` și pe Linux, ca să iterezi rapid fără Mac.
- `WatchApp`: randare, input, haptic, sunet, notificări. Trimite acțiuni către `FarmCore` și primește evenimente. Nu conține reguli de joc.
- `PhoneHost`: aplicație iPhone minimală, necesară ca să livrăm IPA-ul cu aplicația de ceas în el. Afișează starea și păstrează o copie a salvării primită prin WatchConnectivity.
- `ArtPipeline`: scripturile care generează grafica.
- Toate datele (culturi, rețete, clădiri, niveluri) stau în fișiere JSON validate de teste, nu în cod.
- Proiectul Xcode se generează din text (XcodeGen sau Tuist), ca să nu editezi manual `.pbxproj`.

**Timpul.** Fiecare timer salvează momentul absolut de final. Nu decrementa contoare. La deschidere calculezi tot ce s-a terminat cât jocul a fost închis, inclusiv cozile de producție care continuă una după alta. Ceas dat înapoi: timerele nu merg în minus și nu se strică nimic.

**Salvarea.** Scriere atomică la fiecare acțiune importantă și la trecerea în fundal, cu ultimele 3 copii păstrate, versiune de schemă și migrare. Dacă fișierul curent este corupt, revii automat la copia anterioară. O reinstalare peste jocul existent nu are voie să piardă nimic.

## 5. Mecanicile

Bucla principală: **plantezi → recoltezi → hrănești animale / produci bunuri → livrezi sau vinzi → XP și monede → nivel nou → deblochezi → extinzi.** Tensiunea vine din spațiul limitat de depozitare și din timp.

Valorile de mai jos vin din ghiduri publice Hay Day, unele vechi și uneori contradictorii. Cele cu `*` sunt neconfirmate: folosește-le ca punct de plecare și ajustează-le cu simulatorul de economie (secțiunea 10).

### 5.1 Câmpuri și culturi

- Sămânța este chiar recolta: plantezi 1, recoltezi 2. Deci poți rămâne fără sămânță. Când ai 0 dintr-o cultură, o poți cumpăra scump, ca să nu te blochezi niciodată.
- Culturile nu se usucă și nu mor niciodată.
- Plantarea și recoltarea se fac **trăgând cu degetul peste mai multe parcele**, nu cu tap pe fiecare.
- Recolta merge în siloz. Siloz plin = nu poți recolta, cu mesaj clar și scurtătură spre vânzare sau upgrade.
- Fiecare recoltare are o șansă mică să dea un material de upgrade.

| Cultură | Nivel | Timp | XP | Preț de bază |
|---|---|---|---|---|
| Grâu | 1 | 2 min | 1 | 1 |
| Porumb | 2 | 5 min | 1 | 2 |
| Soia | 5 | 20 min | 2 | 3 |
| Trestie de zahăr | 7 | 30 min | 3 | 4 |
| Morcov | 9 | 10 min | 2 | 2 |
| Indigo | 13* | 2 h | 5 | 7 |
| Dovleac | 15* | 3 h | 6 | 9 |
| Ardei iute | 25* | 4 h | 7 | 10 |
| Roșie | 30* | 6 h | 8 | 12 |
| Căpșună | 34* | 8 h | 10* | 14* |
| Cartof | 35 | 3 h 40 min | 7 | 10 |

Prețul maxim la tarabă = preț de bază × 3,6 (grâu 36 de monede la 10 bucăți, porumb 72).

Parcele maxime: 6* la nivelul 1, 9 la 3, 12 la 5, 15 la 7, 18 la 9, apoi crește treptat.

**Pomi:** se plantează o dată, dau fructe de câteva ori, apoi se usucă și se taie cu ferăstrăul. Mărul: nivel 15, 160 de monede, 16 h pe recoltă, 7 XP. Adaugă și tufe de zmeură și cireși, cu valori alese de tine.

### 5.2 Animale

Hrănești animalul → produce → colectezi trăgând cu degetul → îi este iar foame. Fără hrană nu produce, dar nu moare.

| Animal | Nivel | Produs | Timp | Pe țarc | Hrana (1 porție de rețetă) |
|---|---|---|---|---|---|
| Găină | 1 | ou | 20 min | 6 | 2 grâu + 1 porumb |
| Vacă | 6 | lapte | 1 h | 5 | 1 porumb + 2 soia |
| Porc | 10 | bacon | 4 h | 5 | 2 morcov + 1 soia |
| Oaie | 16 | lână | 6 h | 5 | 3 grâu + 1 soia |
| Capră | 32 | lapte de capră | 8 h | 4 | 1 grâu + 1 porumb + 2 morcov |

O rețetă dă 3* porții de hrană. Timp la moară: 5, 10, 20, 30, 40 de minute, în ordinea din tabel. Fiecare animal are stări vizibile: flămând, mănâncă, produce, gata (cu produsul vizibil pe el sau lângă el).

### 5.3 Producție

Tragi produsul în clădire, ingredientele se consumă imediat, iar bunurile se fac pe rând într-o coadă. Coada pornește cu 2–3 locuri și se extinde cu diamante. Produsele gata așteaptă în fața clădirii până le colectezi și merg în hambar.

**Măiestrie:** orele de producție acumulate dau 3 stele pe clădire: mai multe monede, mai mult XP, apoi timp cu 15% mai scurt.

| Clădire | Nivel | Cost |
|---|---|---|
| Brutărie | 2 | 20 |
| Moară de hrană | 3 | 5 |
| Lăptărie | 6 | 50 |
| Moară de zahăr | 7 | 350 |
| Popcorn | 8 | 1.180 |
| Grătar | 9 | 730 |
| Cuptor de plăcinte | 14 | 3.100 |
| Război de țesut | 17 | 4.800 |
| Cuptor de torturi | 21 | 14.200 |
| Topitorie | 24 | 11.000 |

| Produs | Nivel | Timp | Ingrediente | XP | Preț de bază |
|---|---|---|---|---|---|
| Pâine | 2 | 5 min | 3 grâu | 3 | 6 |
| Pâine de porumb | 7 | 30 min | 2 porumb, 2 ouă | 8 | 20 |
| Fursecuri | 10 | 1 h | 2 grâu, 2 ouă, 1 zahăr brun | 13 | 29 |
| Smântână | 6 | 20 min | 1 lapte* | 6* | 14* |
| Unt | 9 | 30 min* | 2 lapte* | 10* | 23* |
| Brânză | 12* | 1 h* | 3 lapte* | 15* | 34* |
| Zahăr brun | 7 | 20 min | 1 trestie | 4* | 9* |
| Zahăr alb | 13* | 40 min* | 2 trestie* | 6* | 14* |
| Popcorn | 8 | 30 min* | 2 porumb* | 4* | 9* |
| Popcorn cu unt | 16* | 1 h* | 2 porumb, 1 unt* | 15* | 35* |
| Clătite | 9 | 30 min* | 3 ouă, 1 zahăr brun* | 13* | 30* |
| Ouă cu bacon | 11* | 1 h* | 4 ouă, 2 bacon* | 24* | 56* |
| Plăcintă de morcovi | 14* | 1 h* | 3 morcov, 2 grâu, 1 ou* | 10* | 23* |
| Plăcintă de dovleac | 15* | 2 h* | 3 dovleac, 2 grâu, 1 ou* | 19* | 44* |
| Pulover | 17* | 2 h* | 2 lână* | 18* | 42* |
| Căciulă albastră | 19* | 1 h* | 1 lână, 1 indigo* | 13* | 31* |
| Lingou argint / aur / platină | 24 | 8 / 12 / 16 h | 3 minereuri de același fel | – | – |

Completează tu cu rețete originale până la cel puțin 45 de produse, astfel încât fiecare cultură și fiecare produs animal să fie util în minimum 3 rețete.

### 5.4 Depozitare

- **Siloz** pentru culturi și fructe, **hambar** pentru produse și materiale. Fiecare pornește de la 50 de locuri.
- Fiecare upgrade dă +25. Upgrade-ul numărul *n* cere câte *n* bucăți din fiecare dintre cele 3 materiale.
- Siloz: cuie, șuruburi, panouri de lemn. Hambar: bolțuri, scânduri, bandă adezivă.
- Materialele cad rar din recoltare, animale, camion, barcă și cutii-surpriză. Favorizează discret materialul care îți lipsește, ca să nu apară frustrarea de a avea 20 de cuie și niciun șurub.

### 5.5 Comenzi și vânzări

- **Camion (nivel 4):** panou cu comenzi de 1–3 tipuri de bunuri, pe monede și XP. Începi cu 1 comandă, ajungi la 9 la nivelul 32. Bifă verde când ai tot. O comandă refuzată se înlocuiește după 6–30 min, în funcție de nivel. Camionul pleacă, se întoarce și descarcă răsplata.
- **Tarabă (nivel 7):** pui cantitate și preț. Vecinii simulați cumpără după un timp care depinde de preț, cerere și reclamă. O reclamă gratuită la 30 de minute.
- **Ziarul:** oferte de la fermieri simulați, reînnoite la câteva minute. Aici cumperi ce îți lipsește.
- **Vizitatori:** vin la gard și cer un produs, plătind 60–70% din prețul maxim. Îi poți refuza.
- **Barcă (nivel 17, debarcader de reparat):** 3 feluri de bunuri × 3 lăzi, timp limitat (16 h). Plată pe fiecare ladă, bonus și cupoane dacă o umpli complet.
- Generatorul de comenzi cere doar ce poți produce și se uită la ce ai deja. Niciodată toate comenzile imposibile simultan.

### 5.6 Progres și restul sistemelor

- XP total pentru nivel: 3 → 14, 4 → 30, 6 → 220, 7 → 370, 8 → 490, 9 → 790, 10 → 960. Interpolează 2 și 5, apoi continuă curba lin până la nivelul 50. Fiecare nivel deblochează ceva.
- **Monede** pentru construit, **diamante** pentru grăbit și locuri în coadă, **cupoane** pentru decorațiuni și animale de companie. Diamantele se câștigă doar jucând: niveluri, realizări, roată, cutii. **Zero cumpărături reale, zero reclame.**
- **Extindere:** terenul este împărțit în zone; deblocarea cere acte, ciocane și țăruși plus un nivel minim. Copacii, pietrele și mlaștinile se curăță cu unelte.
- **Roata norocului** zilnică, **cutii-surpriză** care apar prin fermă, **ajutorul de fermă** (nivel 14) care aduce un produs cerut, apoi se odihnește 2 h.
- **Mină (24):** lopată, dinamită și TNT dau minereuri. **Pescuit (27):** minijoc de tensiune controlat cu Digital Crown. **Oraș (34):** tren, vizitatori și clădiri de servicii, cu reputație separată.
- Realizări pe 3 trepte, decorațiuni, animale de companie, mod de editare a fermei prin mutarea clădirilor.
- Ce era multiplayer (vecini, ziar, derby) este simulat local. Fără server și fără cont.

**Tutorial:** în primele 2 minute, prin acțiune și nu prin text: recoltezi grâul copt, plantezi, faci pâine, hrănești găinile. Texte de cel mult 6 cuvinte. Primele creșteri sunt accelerate.

## 6. Controale pe un ecran de 46 mm

Aici se câștigă sau se pierde jocul. Totul se joacă cu **un singur deget plus Digital Crown**.

- **Mod normal:** drag mută camera cu inerție și margini elastice. Digital Crown face zoom continuu, cu haptic fin la cele 3 trepte: ansamblu, lucru, detaliu.
- **Tap pe o parcelă, un țarc sau o clădire:** camera se centrează lin și jos apare tava cu unelte (semințe, seceră, hrană, coș, rețete).
- **Mod unealtă:** apuci unealta și tragi peste ținte. Fiecare țintă atinsă reacționează imediat, cu animație, haptic și sunet care urcă ușor în ton. Lângă marginea ecranului camera se deplasează singură. Interpolează traseul între evenimente, ca o mișcare rapidă să nu sară parcele.
- Unealta se desenează **deasupra degetului**, ca să vezi ce atingi.
- Zonă de atingere de minimum 40 pt. La ambiguitate câștigă obiectul care este gata.
- **HUD minim:** nivel cu inel de XP, monede, diamante. Dispare când tragi, revine după.
- **Buton „Ce e gata”:** plimbă camera la următorul lucru care are nevoie de tine. O vizită utilă trebuie să încapă în 20–30 de secunde.
- Meniuri pe tot ecranul, cu pictograme mari, derulate cu Digital Crown. Cel mult 2 niveluri de adâncime.
- Haptic diferit pentru recoltare, produs gata, nivel nou, eroare. Rărește-l la drag rapid, ca să nu devină zgomot.

**Notificări locale:** cel mult una la 30 de minute, grupate („3 lucruri sunt gata”), cu opțiune de oprire și ore de liniște.

## 7. Grafica

Direcție: **fermă izometrică 3D prerandată**, caldă și lucioasă, ca un set de jucării foarte bine făcut: forme rotunjite, lumină de după-amiază, umbre moi, culori saturate dar armonioase. Prerandarea oferă calitatea unui render offline la costul unui sprite.

**Pipeline:**

1. Modelezi totul procedural în Blender, headless (`bpy`), cu o singură cameră ortografică, o singură schemă de lumină și o paletă comună. Dacă Blender nu poate fi instalat în mediul tău, spune-mi imediat și propune alternativa.
2. Randezi cu ocluzie ambientală, lumină indirectă și umbre moi. Render la 4× și reducere cu filtru bun la dimensiunea exactă în pixeli a zoom-ului maxim.
3. Exporți sprite, umbră separată și ancoră; împachetezi în atlasuri de cel mult 2048 × 2048, cu margini și mipmaps.
4. Sprite-urile finale sunt în repo; build-ul nu are nevoie de Blender.

**Cerințe de calitate:**

- Fiecare cultură: 4 stadii de creștere, recognoscibile dintr-o privire, plus legănat în vânt cu faze diferite.
- Fiecare animal: repaus, mers, mâncat, produs gata, fericit. Minimum 8 cadre pe ciclu.
- Fiecare clădire: repaus și lucru (fum, roți, lumină în geam), plus produsele gata așezate fizic în față.
- Viață în fundal: iarbă, apă animată, fluturi, frunze, umbre de nori, fum. Ciclu zi/seară prin nuanțare ieftină și ferestre luminate.
- Animație cu anticipare, squash & stretch și revenire elastică. Recolta sare din pământ și zboară în arc spre siloz; monedele zboară spre contor.
- Pixeli curați la 416 × 496: fără sprite-uri mărite peste rezoluția lor, fără margini neclare sau halouri.

**Autocritică obligatorie:** la fiecare set de grafică te uiți la capturi la dimensiune reală și mărite, notezi de la 1 la 10 lizibilitatea, coerența luminii, silueta și farmecul, și refaci tot ce este sub 8. Primul set (o parcelă de grâu, o găină, brutăria, terenul) se finisează complet înainte să produci restul în serie.

## 8. Performanța: 60 FPS

Bugetul este de 16,6 ms pe cadru. Ținte:

- Cel mult 8 ms de lucru CPU pe cadru în scena cea mai încărcată.
- Cel mult 40 de draw calls și 400 de noduri vizibile. Memorie sub 200 MB; verifică pe ceas cât are aplicația disponibil și ajustează.

Reguli:

- Terenul este copt în bucăți mari de textură. Ce nu se vede nu se actualizează și nu se animează.
- `ignoresSiblingOrder = true`, ordine Z explicită, sprite-uri grupate pe atlas ca să se deseneze împreună.
- Fără `SKPhysics`, `SKLightNode`, `SKEffectNode` sau `SKShapeNode` în timpul jocului. Umbrele și lumina sunt precalculate. Shadere numai dacă măsurătoarea pe ceas arată că încap în buget.
- Pooling pentru particule, texte și monede. Zero alocări în bucla de cadru. Texturile se încarcă înainte de a fi afișate.
- Logica rulează la evenimente sau o dată pe secundă, nu la fiecare cadru. Salvarea rulează în afara firului principal.
- Interfața SwiftUI de deasupra scenei nu se reevaluează la fiecare cadru.
- **Calitate adaptivă:** dacă media scade sub 58 FPS timp de 2 secunde, reduci pe rând particulele, viața de fundal și animațiile îndepărtate. Nu reduci niciodată rezoluția și nici răspunsul la atingere.
- Când mâna este coborâtă sau aplicația este inactivă, scena se oprește complet, pentru baterie.

**Măsurare:** ecran de diagnostic ascuns (5 tapuri pe versiune) cu FPS mediu, p95 și p99 ale timpului pe cadru, cadre pierdute, noduri, memorie și stare termică, plus un **test automat de 3 minute** care plimbă camera prin ferma cea mai încărcată și afișează PASS/FAIL. PASS = medie ≥ 59 FPS și sub 1% cadre peste 20 ms.

Simulatorul nu dovedește performanța de pe ceas. Până nu îți trimit rezultatul testului de pe ceasul meu, scrii „60 FPS nedovedit”. Low Power Mode și supraîncălzirea pot limita sistemul; afișează starea lor în test.

## 9. Build, instalare și reînnoire la 7 zile

Situația mea: **Apple ID gratuit, fără Mac propriu, PC cu Windows, iPhone asociat cu ceasul.** Mac-ul gratuit este runner-ul macOS din GitHub Actions, disponibil pentru repo public. Am mai făcut jocuri cu această metodă și funcționează.

**Pasul zero:** caută în repo-urile mele la care ai acces un joc anterior cu workflow de IPA și script de instalare. Dacă îl găsești, reutilizează metoda aceea, pentru că este deja dovedită. Restul secțiunii se aplică unde metoda veche nu acoperă.

**Build pe GitHub Actions:**

- Runner `macos-26` cu o versiune stabilă de Xcode 26, fixată explicit.
- La fiecare push: teste `FarmCore`, build de ceas, rulare în simulatorul Series 10 de 46 mm, capturi de ecran automate din scene fixe.
- Pune capturile unde le poți deschide și **uită-te la ele** înainte să spui că arată bine.
- La tag: build de dispozitiv fără semnătură, împachetat ca IPA cu structura corectă: `Payload/PhoneHost.app/Watch/WatchApp.app`. Publică-l în Releases.
- CI verifică IPA-ul: aplicația de ceas este în el, `WKCompanionAppBundleIdentifier` este corect, bundle ID-ul ceasului este prefixat cu cel al iPhone-ului, arhitectura este potrivită pentru Series 10.

**Constrângerile contului gratuit:**

- Profilul expiră după 7 zile. Sunt permise cel mult 3 aplicații pe dispozitiv și 10 App ID-uri la 7 zile.
- De aceea: exact 2 bundle ID-uri, stabilite acum și **neschimbate niciodată**. Fără App Groups, iCloud, push, widget sau extensii.
- Reînnoirea se face **peste** aplicația existentă, cu același Apple ID și aceleași bundle ID-uri. Nu dezinstala niciodată, fiindcă se pierde salvarea.

**Instalare și reînnoire pe Windows:** livrează `REINNOIESTE.bat`, pe care dau dublu-click și care:

1. ia ultimul IPA din Releases (sau îl folosește pe cel local dacă nu există internet);
2. verifică iPhone-ul, ceasul și driverele Apple, cu mesaje clare în română;
3. semnează și instalează pe iPhone și pe ceas;
4. confirmă versiunea instalată și data la care expiră.

Pentru semnare, evaluează în această ordine: metoda din jocul meu anterior, apoi WatchBridge (`AdminZachary/WatchBridge`: instalează aplicații companion de ceas de pe Windows și le resemnează înainte de cele 7 zile, din tray), apoi Sideloadly. Atenție: există rapoarte că Sideloadly 0.72 elimină aplicația de ceas din IPA, deci verifică versiunea. Dacă unealta aleasă nu are linie de comandă, scriptul o deschide cu totul pregătit, iar tu îmi spui exact ce click rămâne. Nu pretinde că este un singur buton dacă nu este.

Dacă vreodată folosesc un Mac, livrează și `reinnoieste.command`, care face același lucru cu `xcodebuild` și `devicectl`.

**Securitate:** parola Apple ID nu ajunge niciodată în repo, în GitHub Secrets, în scripturi sau în chat. O introduc eu, doar în unealta de semnare. Nu comite IPA-uri semnate, certificate, UDID-uri sau profiluri.

Scrie `INSTALARE.md` pentru începători: prima instalare, Developer Mode pe iPhone și pe ceas, reînnoirea și cele mai frecvente 8 erori cu rezolvarea lor.

## 10. Testare

- **Unitare:** plantare, recoltare, siloz plin, cozi, progres offline, ceas dat înapoi, upgrade-uri, comenzi, migrare și recuperare a salvării.
- **Invarianți pe 10.000 de secvențe aleatorii de acțiuni:** nicio cantitate negativă, niciun obiect duplicat sau pierdut, capacitatea respectată, niciodată blocaj fără acțiune posibilă.
- **Simulator de economie:** trei jucători-robot (3, 8 și 20 de vizite pe zi) joacă 60 de zile. Raportează nivelul în timp, monedele, blocajele și produsele inutile. Ajustează datele până când nivelul 10 vine în 1–3 zile pentru jucătorul mediu și nicio vizită nu este lipsită de ceva de făcut.
- **Instalare peste:** test că salvarea versiunii precedente se încarcă în cea nouă.
- **UI în simulator:** tutorialul cap-coadă, drag peste 9 parcele, fiecare meniu deschis și închis.

## 11. Etapele și porțile lor

| Etapă | Livrezi | Poarta |
|---|---|---|
| 0. Lanțul de instalare | aplicație de probă cu un sprite animat și contor FPS, IPA, script Windows | **o instalez pe ceasul meu și pornește** |
| 1. Felia verticală | 9 parcele, grâu și porumb, găini, moară, brutărie, siloz, hambar, camion, cu grafică finală | se simte ca un joc real; testul de FPS trece pe ceas |
| 2. Nucleul | nivelurile 1–15, tarabă, ziar, vizitatori, upgrade-uri, notificări, tutorial | simulatorul de economie este în ținte |
| 3. Extinderea | barcă, pomi, extindere teren, măiestrie, roată, cutii, realizări, mod de editare | nivelurile 1–25 complete |
| 4. Lumea mare | mină, pescuit, oraș, toate produsele, nivelul 50 | toate sistemele din secțiunea 5 există |
| 5. Finisarea | sunet, muzică, zi/noapte, decorațiuni, optimizare | lista de mai jos este bifată integral |

Etapa 0 este prima deliberat: nu are rost un joc frumos care nu ajunge pe ceas. Cât aștepți testul meu, continuă cu `FarmCore` și cu grafica, dar nu declara etapa închisă.

## 12. Gata înseamnă

- [ ] Se instalează pe Series 10 46 mm cu Apple ID gratuit și pornește.
- [ ] Reînnoirea păstrează progresul, verificat pe ceasul real.
- [ ] Testul de performanță dă PASS pe ceasul real, în ferma de nivel 50.
- [ ] Toate sistemele din secțiunea 5 merg cap-coadă, fără texte sau grafică provizorie.
- [ ] O vizită completă de fermă se face în 30 de secunde cu un deget.
- [ ] Toate testele trec; 30 de minute de joc automat fără crash și fără creștere de memorie.
- [ ] Niciun nume, personaj sau asset Supercell în repo.
- [ ] `INSTALARE.md`, `DECISIONS.md` și `PROGRESS.md` sunt la zi.

## 13. Începe acum

1. Salvează `SPEC.md`, caută metoda de instalare din jocurile anterioare și verifică ce unelte ai în mediu (Swift, Blender, acces GitHub).
2. Spune-mi în cel mult 10 rânduri planul, riscurile reale și ce ai nevoie de la mine.
3. Pornește direct etapa 0, fără să aștepți confirmare.
