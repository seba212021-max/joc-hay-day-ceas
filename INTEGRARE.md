# Cum pui ferma într-o aplicație cu mai multe jocuri

Pentru cine face aplicația-meniu (tu sau o altă sesiune Claude). Exemplul care merge este `Apps/Colectie`: un meniu care deschide și închide jocul, folosit la teste.

## Pașii

1. Copiază `Packages/Ferma` în proiectul nou și adaugă-l ca pachet local. Aplicația de ceas folosește `FermaJoc`, cea de iPhone `FermaTelefon`. Cere watchOS 10 și iOS 17.
2. Pe ceas, deschide jocul așa:

   ```swift
   import FermaJoc
   if inFerma { FermaRootView(onExit: { inFerma = false }, link: puntea) } else { MeniulTau() }
   ```

   `onExit` face să apară butonul **Exit** în meniul fermei. Ecranul trebuie scos de tot la ieșire (cu `if`, ca mai sus), nu doar acoperit: atunci se opresc scena, sunetul și temporizatoarele și se scrie salvarea.
3. Pe iPhone, pune `FermaPhoneView(link: puntea)` pe o pagină a aplicației.
4. `puntea` este `Apps/Shared/Bridge.swift`. O aplicație are o singură `WCSession`, deci un singur obiect o ascultă și împarte mesajele între jocuri. Ale fermei au cheia `ferma`. Fără punte jocul merge, dar nu se fac copii pe iPhone.
5. Pentru fișierele `.fermasave`, copiază `UTExportedTypeDeclarations` din `project.yml` în aplicația de iPhone.

## Ce folosește ferma, ca să nu se calce cu alte jocuri

| | |
|---|---|
| Salvarea | `Application Support/Ferma`, atât pe ceas, cât și pe iPhone |
| Notificări | identificatoare care încep cu `ferma.`; le șterge doar pe ale ei |
| Sunet | categoria `ambient`, oprită la ieșire |
| Resurse | în pachetul modulului, nu în aplicație |

## Progresul fermei, la trecerea în aplicația nouă

Fiecare aplicație are spațiul ei, deci o aplicație cu **alte** identificatoare pornește cu o fermă goală. Sunt două căi:

- **Recomandat:** aplicația comună păstrează `ro.fermadebuzunar.joc` și `ro.fermadebuzunar.joc.watchkitapp`, folosește același Apple ID și se instalează peste ferma existentă. Ferma rămâne.
- Aplicația comună are identificatoare noi. Înainte de trecere fă o copie cu **Back up from watch**, salveaz-o în Fișiere, apoi pune-o în aplicația nouă cu **Send a farm to the watch…**. Dezinstalează jocul vechi abia după ce vezi ferma în cel nou. Copia prin iPhone **nu este încă dovedită** pe dispozitive reale (vezi `PROGRESS.md`), așa că încearc-o înainte să te bazezi pe ea.
