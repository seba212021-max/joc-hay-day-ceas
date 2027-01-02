# Stadiul lucrului

Actualizat: 2 ianuarie 2027. „Simulator” înseamnă Apple Watch Series 10 (46 mm) în CI. **Nimic nu este testat încă pe ceasul real**; lista este în [TESTE-ACASA.md](TESTE-ACASA.md).

| Etapa | Stare | Ce mai lipsește |
|---|---|---|
| 0. Lanțul de instalare | IPA nesemnat din CI, script Windows verificat fără telefon | instalarea pe ceasul real |
| 1. Reguli | gata: 43 de teste, 10.000 de secvențe la întâmplare, simulare de 60 de zile cu trei feluri de jucători | — |
| 2. Harta și atingerea | gata; în simulator: recoltă trasă peste 9 câmpuri, zoom cu coroana | confirmare pe ceas: atingere, coroană, 60 FPS |
| 3. Grafica | gata: 638 de desene în stilul din `STIL.md`, acceptate pe 30 decembrie 2026 | — |
| 4. Meniuri și sisteme | gata; în simulator toate cele 17 meniuri se deschid și se închid | echilibrare după joc real |
| 5. Finisaj | tutorial, sunet, notificări, diagnostic, copii pe iPhone | test de 3 minute pe ceas, baterie |

## Măsurat în simulator, pe ferma plină (nivel 50)
| | Măsurat | Limită |
|---|---|---|
| Noduri pe ecran | 240–254 | 400 |
| Desenări pe cadru (estimare din scenă) | 25–27 | 40 |
| Memorie | 114 MB la pornire, apoi 41–55 MB | 200 MB |

Jocul automat a rulat 30 de minute fără cădere; memoria medie a mers de la 51 la 52 MB.

## Versiunea 0.9.0
Toate verificările automate au trecut pe codul final: reguli, desene, 4 teste de interfață, 30 de minute de joc automat, IPA și scriptul de Windows. Versiunea trebuie creată din pagina de versiuni GitHub, cu eticheta `v0.9.0` pe ramura `claude/nice-carson-yxj4jf`; verificările se refac și fișierele se adaugă singure. Verificările au fost refăcute și au trecut și după traducerea textelor în engleză.

## Verificarea finală, 2 ianuarie 2027
Reparat: jocul se putea închide singur la ieșirea spre alt meniu; rândurile derulate treceau peste titlul meniului. Probe noi, trecute în simulator:
- jocul deschis dintr-un meniu cu mai multe jocuri (`Apps/Colectie`): ferma rămâne după ieșire și după închiderea bruscă, procesorul se liniștește, iar memoria rămâne aceeași după 12 intrări;
- instalarea peste jocul existent, de două ori: ferma rămâne;
- folderul pentru PC (`scripts/pachet-pc.sh`), dezarhivat pe Windows: scriptul ia jocul din el și pregătește unealta de semnare;
- ecranul aplicației de pe iPhone se deschide.

## Ce nu este dovedit
- **60 FPS pe ceas.** Simulatorul nu spune nimic despre viteza ceasului. Decide testul de 3 minute.
- **Instalarea și reînnoirea** cu Apple ID gratuit, pe iPhone-ul și ceasul tău.
- **Copia fermei între ceas și iPhone.** Încercată în simulator cu iPhone și ceas împerecheate (`.github/workflows/telefon.yml`): telefonul simulat nu recunoaște jocul instalat pe ceas, deci copia nu a putut pleca. Nu se știe dacă este o limită a simulatorului; se vede abia pe dispozitivele reale.
- **Sunetul și vibrațiile**, care nu se pot judeca din capturi.
