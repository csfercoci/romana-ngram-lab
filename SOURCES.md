# Surse folosite (sesiunea locală)

Nu folosim OpenSubtitles/OPUS: frecvențele RO sunt contaminate de traduceri fără diacritice.

## Leipzig Corpora Collection (CC BY)

- `ron_news_2024_1M` — build 2025-02-12, ~1M propoziții
- `ron_wikipedia_2021_1M`
- Cache: `C:/dev/DictateKeyboard/tools/glide-dict/dist/corpora/`
- Citare: Goldhahn, Eckart & Quasthoff, LREC 2012; © Universität Leipzig / SAW / InfAI

De aici s-au generat `scripts/dist/ro.json`, `ro_bigrams_150k.txt`, `ro_trigrams_100k.txt`.

## readerbench/ro-stories (HuggingFace, Apache-2.0)

- https://huggingface.co/datasets/readerbench/ro-stories — beletristică RO, 19 autori, 1263 texte, ~2,55M cuvinte.
- Text cu diacritice vechi (ş/ţ), normalizat la ș/ț la conversie.
- `scripts/ro_stories.py` descarcă CSV/XLSX în `data/ro-stories/` (gitignored) și scrie runs. Corpusul nu se redistribuie în repo.
- Ponderare față de Leipzig prin `--repeat`.

## EUR-Lex (reutilizare permisă)

Pagina: https://eur-lex.europa.eu/content/help/data-reuse/reuse-contents-eurlex-details.html?locale=ro

- Reutilizare gratuită, cu respectarea condițiilor de copyright.
- **Data dump** (`datadump.publications.europa.eu`) descărcat prin sesiunea EU Login existentă în browserul local: `LEG_RO_HTML_20261220_01_00.zip` (35 525 acte HTML în vigoare, ~2,7 GB). Contul s-a creat pe adresa de Gmail, la cererea utilizatorului.
- Calea fără login: SPARQL Cellar + HTML EUR-Lex (`legal-content/RO/TXT/HTML/?uri=CELEX:…`), documentată pe aceeași pagină. Importator: `scripts/import_eurlex.py` → `data/eurlex/` (gitignored).
- Numărare peste dump: `scripts/count_eurlex_html.py` → `data/eurlex/words.json`.
- CoRoLa rămâne indisponibil la descărcare; nu se ocolește.

## Hunspell

Dicționar wooorm `ro` (build-time only). Shim: `scripts/bin/hunspell.py` (spylls), pe Windows fără binar nativ.
