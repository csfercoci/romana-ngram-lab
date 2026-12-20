# Romanian n-gram lab

Laborator pentru investigarea și îmbunătățirea restaurării diacriticelor și a predicției în tastatura [DictateKeyboard](https://github.com/csfercoci/DictateKeyboard). Scopul este construirea și evaluarea unor tabele de bigrame și trigrame românești din surse documentate și utilizabile legal.

**Stadiu:** cercetare și pregătire. Nu există încă un corpus oficial curățat, un model nou evaluat sau o autorizație de redistribuire a datelor CoRoLa. Nu înlocuiți datele aplicației pe baza acestui repository fără evaluare.

## Context

Aplicația folosește un dicționar cu frecvențe per formă și tabele de context. `vad` și `văd` sunt ambele forme românești valide; o frecvență globală nu este suficientă pentru a decide între „un vad” și „eu văd”. Corpusurile care omit diacriticele pot distorsiona atât frecvențele, cât și contextul.

Tabelele românești existente provin, conform documentației upstream, din Leipzig `ron_news_2024_1M`. Arhiva locală analizată conține un milion de propoziții, iar o numărare orientativă a găsit `văd` 1.804, `vad` 447, `dacă` 32.288 și `daca` 4.480. Unele forme fără diacritice sunt totuși cuvinte corecte; aceste numere nu reprezintă un procent de erori. Corpusul nu este inclus aici.

Detalii, drepturi, limite și procedură: [SURSE_SI_PLAN.md](SURSE_SI_PLAN.md). Atribuirea copiată din proiect este în [ATTRIBUTION.upstream.md](ATTRIBUTION.upstream.md).

## Scripturi existente

`scripts/` conține copii ale instrumentelor din `tools/glide-dict/` din DictateKeyboard, baza `76f0d330`:

* `generate_ngrams.py`, `ngramcount.py`, `wordfilter.py`: descarcă pachete Leipzig, extrag propoziții și generează tabele.
* `eval_ngrams.py`: compară predicția next-word pe seturi de antrenare și de test Leipzig.
* `eval_accent_restoration.py`: simulare separată pentru restaurarea diacriticelor; necesită dicționar, bigrame și un fișier de test furnizate explicit. Nu substituie testele Kotlin ale aplicației și poate diverge de codul curent.

Scripturile sunt punct de plecare, nu suportă încă direct importul din Portalul Legislativ sau EUR-Lex. Necesită Python 3; folosesc modulele standard Python. Comenzi exemplu, din rădăcina repository-ului:

```shell
python scripts/generate_ngrams.py ro --pkg ron_news_2024_1M
python scripts/eval_ngrams.py --train ron_news_2024_1M --test ron_wikipedia_2021_1M
python scripts/eval_accent_restoration.py --help
```

Descărcările pot fi mari și trebuie făcute numai după verificarea condițiilor sursei. Scripturile scriu implicit în `scripts/dist/`, ignorat de Git. Nu urcați corpusuri brute, date personale, chei sau tabele derivate fără verificarea drepturilor și a provenienței.

## Următoarea sesiune

1. Verifică sursele și condițiile de acces/reutilizare, apoi documentează versiunile și licențele datelor efectiv folosite.
2. Construiește un importator reproductibil pentru un eșantion oficial permis; păstrează metadatele și separă textele originale de cele consolidate.
3. Măsoară calitatea diacriticelor, duplicatele și reprezentativitatea, fără să corectezi automat toate formele ambigue.
4. Separă corpusurile de antrenare, calibrare și evaluare pe document/sursă, înainte de numărare; folosește și exemple conversaționale cu proveniență și drepturi verificate.
5. Generează bigrame și trigrame împreună; compară cu baseline-ul aplicației și raportează restaurări corecte, modificări greșite, predicție, dimensiune și consum.
6. Validează integrarea în codul real al aplicației și numai apoi propune înlocuirea tabelelor.

Codul copiat este furnizat sub [Apache-2.0](LICENSE); drepturile asupra corpusurilor și tabelelor sunt separate și trebuie verificate individual.
