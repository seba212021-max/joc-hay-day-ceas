# Cum instalezi „Ferma de Buzunar”

Ghid pentru începători. Prima instalare durează cam 30 de minute, reînnoirea de la 7 zile cam 5 minute.

## Ce trebuie să știi înainte

- Cu un **Apple ID gratuit**, orice aplicație instalată de tine merge **7 zile**. După aceea nu mai pornește până nu o reînnoiești. Progresul rămâne.
- Reînnoirea **nu este un singur buton**. `REINNOIESTE.bat` descarcă jocul, îl verifică și pregătește unealta, dar autentificarea și instalarea le confirmi tu, cu câteva clickuri.
- Un Apple ID gratuit poate avea cel mult **3 aplicații instalate** în același timp pe un dispozitiv și **10 identificatoare noi în 7 zile**. Jocul folosește două identificatoare (iPhone și ceas) și nu le schimbă niciodată.
- **Nu dezinstala jocul** ca să îl reînnoiești. Dezinstalarea șterge ferma. Reînnoirea se face peste el.
- Parola Apple ID o scrii **doar** în fereastra uneltei de semnare. Scripturile nu o cer și nu o păstrează.

Ai nevoie de: un PC cu Windows 10 sau 11, un cablu pentru iPhone, iPhone cu iOS 17 sau mai nou, Apple Watch cu watchOS 10 sau mai nou.

## Prima instalare, pe Windows

1. Instalează **Apple Devices** din Microsoft Store și pornește-l o dată.
2. Conectează iPhone-ul prin cablu, deblochează-l și apasă **Ai încredere**.
3. Dacă ai folderul pregătit pentru PC (`Ferma-de-Buzunar-PC.zip`, dezarhivat cu click dreapta > **Extract All**), deschide-l. Altfel, descarcă `REINNOIESTE.bat` de pe [pagina cu versiuni](https://github.com/seba212021-max/joc-hay-day-ceas/releases/latest). Fă dublu-click pe `REINNOIESTE.bat`. Dacă Windows spune „Windows protected your PC”, apasă **More info**, apoi **Run anyway**.
4. Scriptul ia jocul din folder sau, dacă nu este acolo, îl descarcă în `Documente\Ferma de Buzunar`. Îl verifică și pornește **WatchBridge**, unealta care semnează și instalează.
5. În WatchBridge: alege iPhone-ul, apoi asociază ceasul. Ține ceasul pe mână, deblocat, lângă telefon.
6. Pornește **Developer Mode** (vezi mai jos).
7. Conectează-te cu Apple ID-ul, alege fișierul `FermaDeBuzunar.ipa` (calea este deja copiată: `Ctrl+V`) și pornește instalarea.
8. Pe iPhone: **Configurări > General > VPN și gestionare dispozitiv**, apasă pe Apple ID-ul tău, apoi **Ai încredere**.
9. Deschide **Farm** pe ceas (pe iPhone aplicația se numește **Pocket Farm**).

## Developer Mode

Opțiunea apare abia după ce dispozitivul a fost conectat la o unealtă de dezvoltare.

- **iPhone:** Configurări > Confidențialitate și securitate > Mod dezvoltator > pornit. Telefonul repornește; confirmă după repornire.
- **Ceas:** Configurări > Confidențialitate și securitate > Mod dezvoltator > pornit. Ceasul repornește; confirmă și pe el.

## Reînnoirea, la cel mult 7 zile

1. Conectează iPhone-ul prin cablu. Ține ceasul pe mână, deblocat.
2. Dublu-click pe `REINNOIESTE.bat`.
3. În WatchBridge, cu **același Apple ID**, alege IPA-ul și pornește instalarea.
4. La final, scriptul te întreabă dacă instalarea a reușit și notează data la care expiră.

Ideal o faci în ziua a 6-a. Dacă ai uitat și jocul nu mai pornește, reînnoiește la fel: ferma este tot acolo.

## Pe Mac

Ai nevoie de Xcode, cu Apple ID-ul adăugat în **Settings > Accounts**. Descarcă `reinnoieste.command`, apoi în Terminal: `chmod +x reinnoieste.command` și `./reinnoieste.command`. Scriptul compilează, semnează și instalează pe iPhone și pe ceas.

## Copia de siguranță a fermei

Aplicația de pe iPhone păstrează ultimele 3 copii ale fermei. Apasă **Back up from watch** cu jocul deschis pe ceas. Poți trimite copia în Fișiere sau pe mail și o poți pune înapoi cu **Send a farm to the watch…**. Ceasul te întreabă înainte să înlocuiască ferma de pe el.

## Cele mai frecvente 8 erori

| Ce vezi | Ce faci |
|---|---|
| **„Dezvoltator neidentificat” / „Untrusted Developer”** | Configurări > General > VPN și gestionare dispozitiv > Apple ID-ul tău > Ai încredere. Telefonul are nevoie de internet. |
| **Jocul nu mai este disponibil sau se închide imediat** | Au trecut cele 7 zile. Rulează `REINNOIESTE.bat`. Nu dezinstala. |
| **iPhone-ul nu apare în unealtă** | Deblochează-l, apasă „Ai încredere”, schimbă cablul (unele doar încarcă) și verifică dacă este instalat Apple Devices. |
| **Ceasul nu apare** | Ține-l deblocat pe mână, pe aceeași rețea Wi-Fi cu telefonul și cu Bluetooth pornit. Verifică Developer Mode. Dacă tot nu apare, repornește ceasul și telefonul. |
| **Lipsește opțiunea Developer Mode** | Conectează dispozitivul la WatchBridge sau Xcode, apoi închide și redeschide Configurări. |
| **„Maximum number of apps” / limita de 3 aplicații** | Șterge o altă aplicație instalată cu același Apple ID gratuit. Nu Ferma. |
| **„Maximum App IDs” / limita de 10 identificatoare** | Așteaptă până la 7 zile. Nu schimba identificatorul jocului: ar fi o aplicație nouă, cu o fermă goală. |
| **S-a instalat pe iPhone, dar nu și pe ceas** | Aplicația Watch > lista „Aplicații disponibile” > Farm > Instalează. Dacă lipsește de acolo, unealta a scos aplicația de ceas din IPA; folosește WatchBridge, nu o altă unealtă. |
