# Proveniență și plan experimental

## Baseline actual

În DictateKeyboard la commitul `76f0d330`, tabelele `app/src/main/assets/ime/dict/ro_bigrams.txt` și `ro_trigrams.txt` au 150.000, respectiv 100.000 de intrări și au fost incluse prin commitul `77e187a2`. Documentația proiectului atribuie tabelele corpusului Leipzig `ron_news_2024_1M`. Sursa originală este [Leipzig Corpora Collection](https://wortschatz-leipzig.de/), iar arhiva analizată este `https://downloads.wortschatz-leipzig.de/corpora/ron_news_2024_1M.tar.gz`. Metadatele arhivei indică build 2025-02-12, 1.000.000 propoziții și 21.629.467 tokenuri. Consultați [atribuirea upstream](ATTRIBUTION.upstream.md) și condițiile exacte ale pachetului înainte de reutilizare.

Scripturile curente numără din `*-sentences.txt`; un generator mai vechi folosea `*-co_n.txt`. Documentația upstream numește tabelele livrate agregate Leipzig nemodificate: **modul exact al construirii artefactelor inițiale nu a fost verificat prin reproducere bit-cu-bit**. Păstrați aceeași definiție a vecinătății pentru bigrame și trigrame comparate.

Analiza inițială a textului brut a găsit `văd` 1.804 / `vad` 447, `dacă` 32.288 / `daca` 4.480, `și` 417.700 / `si` 33.486 și 915.117 propoziții cu cel puțin o diacritică românească. Numărătoarea este descriptivă: unele forme neaccentuate sunt corecte sau străine, iar propozițiile fără diacritice nu sunt automat greșite.

## Surse candidate și restricții

* **Biblia Cornilescu** — **de evitat**. Deși traducerea e din 1924, Dumitru Cornilescu a murit în 1975, deci în UE drepturile țin până în 2045 (viață + 70). Unele site-uri o tratează ca domeniu public, dar în România e revendicată de Societatea Biblică. Într-un repo public ar fi riscant. Are într-adevăr dialog și propoziții scurte, dar același registru se obține legal din teatrul și proza domeniului public (mai jos).
* [ro.wikisource.org](https://ro.wikisource.org): opere din domeniu public, diacritice normalizate de comunitate la comma-below. Colector: `scripts/ro_wikisource.py` → `data/wikisource/` (gitignored). Ia dramaturgie și proză cu dialog (Caragiale, Slavici, Creangă, Delavrancea, Negruzzi, Istrati, Rebreanu), exact registrul conversațional. **Fiecare text e verificat înainte de numărare**: un text cu măcar o cedilla (U+015F/U+0163) e respins integral, la fel unul scris fără diacritice — altfel tastatura ar învăța două scrieri pentru același cuvânt. Manifestul acceptat/respins se scrie în `data/wikisource/manifest.json`.

* [readerbench/ro-stories (HuggingFace)](https://huggingface.co/datasets/readerbench/ro-stories): beletristică românească, 19 autori, 1263 de texte, ~2,55M cuvinte (Creangă, Caragiale, Eminescu, Slavici, Rebreanu, Istrati, Sebastian, Iorga). Licență Apache-2.0. Textul e scris cu diacritice vechi (ş/ţ) și se normalizează la ș/ț înainte de numărare. E registrul conversațional pe care îl lipsesc știrile: dialog, propoziții scurte, cuvinte de zi cu zi. Nu e limbaj contemporan („salut”, „mesaj” aproape lipsesc), dar aduce `bine`, `acum`, `cred`, `mâine`. Corpusul **nu se redistribuie** aici: doar linkul și scriptul de pregătire (`scripts/ro_stories.py`); CSV/XLSX rămân în `data/` (gitignored). Ponderarea se face prin `--repeat`.

* [Portalul Legislativ al Ministerului Justiției — termeni](https://legislatie.just.ro/Public/Termeni): descrie reutilizarea textelor legislative oficiale; [serviciul web](https://legislatie.just.ro/serviciulweblegislatie.htm) documentează accesul. Verificați condițiile actuale, protecția bazelor de date, limitele de acces, sursele efective și eventualele date personale. Textele consolidate au statutul precizat de portal. Limbajul este preponderent juridic.
* [EUR-Lex — reutilizare și descărcare](https://eur-lex.europa.eu/content/help/data-reuse/reuse-contents-eurlex-details.html?locale=ro): reutilizare sub condițiile aplicabile; descărcarea în masă necesită EU Login. Verificați fiecare colecție și drepturile terților. Textele pot fi traduceri și au registru administrativ.
* [CoRoLa, Academia Română](https://corola.racai.ro/): corpus de referință cu stiluri variate și prelucrarea diacriticelor. [KorAP CoRoLa](https://korap.racai.ro/) precizează că acest corpus nu este disponibil pentru descărcare integrală sau parțială. Consultați-l doar în condițiile oferite; solicitați permisiune explicită pentru acces sau distribuirea unor date derivate. Nu încercați să ocoliți restricțiile. Sursele pot folosi normele ortografice vechi și noi.
* [DOOM3](https://doom.lingv.ro/): instrument normativ de verificare, nu o sursă de text pentru antrenare. Verificați licența înainte de orice copiere sau distribuire de date.

O sursă oficială nu garantează automat lipsa greșelilor, diacritice complete, echilibru conversațional sau dreptul de redistribuire al oricărei baze de date. Păstrați proveniența și deciziile privind licențele pentru fiecare lot.

## Calitate și evaluare

* Nu eliminați forme românești valide doar fiindcă au un omograf accentuat; verificați paradigmele și numele proprii.
* Filtrați sau ponderați textele suspecte de omisiune sistematică a diacriticelor cu indicatori validați pe exemple etichetate; simpla absență a diacriticelor într-o propoziție nu dovedește o eroare.
* Deduplicați pe document, evitați suprapunerea surselor și separați antrenarea, calibrarea și testarea înainte de a calcula statisticile. Un holdout de propoziții din aceeași sursă nu dovedește generalizarea la conversații.
* Construiți un set manual cu `eu vad` → `eu văd`, `nu vad` → `nu văd`, `să vad` → `să văd`, dar și `un vad` → `un vad`, plus `casă`/`casa`, `să`/`sa`, nume proprii și exemple multilingve. Păstrați explicit etichetele și proveniența.
* Măsurați rata restaurărilor corecte și rata modificărilor dăunătoare, atât în simulare, cât și în testele reale ale tastaturii. Evaluați și acoperirea, predicția, dimensiunea, memoria, latența și diferențele pe domenii.
* Datele și scripturile de aici nu implementează o analiză semantică completă a propoziției; tabelele n-gram folosesc context limitat.
