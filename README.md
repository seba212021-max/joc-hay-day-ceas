# Ferma de Buzunar

Un joc de fermă făcut pentru Apple Watch Series 10 (46 mm). Se joacă direct pe ceas, cu textele în engleză (pe ceas apare ca „Farm”, pe iPhone ca „Pocket Farm”).

- **Instalare și reînnoire:** [INSTALARE.md](INSTALARE.md)
- **Ce este gata și ce nu:** [PROGRESS.md](PROGRESS.md)
- **Teste de făcut pe ceasul real:** [TESTE-ACASA.md](TESTE-ACASA.md)
- **Ferma într-o aplicație cu mai multe jocuri:** [INTEGRARE.md](INTEGRARE.md)
- **Decizii tehnice:** [DECISIONS.md](DECISIONS.md) · **Specificația:** [SPEC.md](SPEC.md) · **Stilul grafic:** [STIL.md](STIL.md)

## Cum este făcut

| Unde | Ce |
|---|---|
| `Packages/Ferma/Sources/FarmCore` | regulile jocului, fără ecran; datele sunt în JSON |
| `Packages/Ferma/Sources/FermaJoc` | jocul de pe ceas; singurul punct de intrare este `FermaRootView` |
| `Packages/Ferma/Sources/FermaTelefon` | ecranul de pe iPhone, cu copii ale fermei |
| `ArtPipeline` | grafica, modelată din cod și randată cu Blender |
| `Apps` | aplicațiile gazdă și testele de interfață |

Proiectul Xcode se generează cu `xcodegen generate`. Regulile se testează și pe Linux: `swift test --package-path Packages/Ferma`.

Proiect personal. Numele, desenele, sunetele și textele sunt originale.
