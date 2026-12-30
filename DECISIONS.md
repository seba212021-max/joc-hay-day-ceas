# Decizii

## Grafică (din 30 decembrie 2026, după `STIL.md`)
- Toate obiectele, solul și culturile sunt modelate din cod (`ArtPipeline/`), randate cu Blender Cycles și exportate ca imagini. Nu se folosesc modele, texturi sau capturi din alte jocuri.
- `kit.py`: material pictat unic (variație de nuanță, muchii deschise, umbră caldă în îmbinări, fibră de lemn), lumină caldă de după-amiază, instanțe prin noduri geometrice, ca un lan să aibă mii de fire fără să coste timp.
- `teren.py`: iarba, drumul și pământul se pictează într-o singură textură, fără repetiție. Firele iau culoarea și lumina solului de sub ele și nu fac umbră unul altuia; altfel iarba „furnică” la mărimea de pe ceas.
- `lanuri.py`, `fapturi.py`, `gospodarie.py`: culturi, animale și clădiri în stilul nou. `proba.py`: scena de probă. `masoara.py`: cifrele din `STIL.md`, secțiunea 2.
- Sprite-urile vechi rămân oprite până la acordul pe scena de probă.

## Reguli de joc
- O clădire ține cel mult 9 produse gata; apoi cere să fie golită. Fără limită, simularea de 60 de zile strângea mii de produse nefolosite.
- Bundle ID-uri fixe: `ro.fermadebuzunar.joc` și `ro.fermadebuzunar.joc.watchkitapp`. Nu se schimbă niciodată, fiindcă s-ar pierde salvarea.
