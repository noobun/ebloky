# ebloky

[![](https://img.shields.io/pypi/v/ebloky?pypiBaseUrl=https%3A%2F%2Ftest.pypi.org&style=flat-square&logo=python&label=PyPi%20(Test)%20Version&link=https%3A%2F%2Ftest.pypi.org%2Fproject%2Febloky%2F
)](https://test.pypi.org/project/ebloky/)

Modul python pentru interacțiunea cu platforma e-bloc (e-bloc.ro).

## **Cuprins**

- [Prezentare generală](#prezentare-generală): scurtă descriere și scop
- [Pornire rapidă](#pornire-rapidă): exemplu minim de utilizare pentru `Ebloky`
- [Arhitectură](#arhitectură): componente principale și responsabilități
- [Detalii de implementare](#detalii-de-implementare): elemente interne importante și decizii de proiectare
- [Utilizare & Exemple](#utilizare--exemple): exemplu de cod și apeluri uzuale
- [Bune practici](#bune-practici): recomandări pentru utilizare sigură
- [Licență](#licență): licența MIT și răspundere

## **Prezentare generală**

`ebloky` este o bibliotecă mică care înfășoară endpoint-urile AJAX ale
e-bloc și oferă metode convenabile pentru încărcarea unei sesiuni și obținerea
resurselor uzuale, precum subiecte de discuții, răspunsuri, documente lunare și
date despre apartament/locație.

Biblioteca se concentrează pe maparea pragmatică a numelor de endpoint-uri la
apeluri Python simple, oferind în același timp un `RequestManager` care
centralizează construirea și executarea cererilor.

## **Quick Start**

Instalați pachetul (din sursă sau prin fluxul de ambalare preferat), apoi folosiți

```python
from pathlib import Path
from ebloky import Ebloky

e = Ebloky(verbose=1)

# incarca o sesiune bazata pe cookie existent
session = {
    "PHPSESSID": "YOUR_SESSION_ID",
    "ASID": 123,
    "APID": 456,
    "username": "you@example.com",
}
e.loadssession(session)

# incarca documentele din 2025-10
docs = e.getDocumentsForMonth(2025, 10)
print(docs)

# descarca documentul cu id-ul 42
# e.downloadDocument(docid=42, path=Path("factura-42.pdf"))

# descarca documente dupa interval de date si pattern regex
from datetime import date
import re
pattern = re.compile(r".*invoice.*")
e.getDocsInRange(
    pattern=pattern,
    start=date(2025, 9, 1),
    end=date(2025, 10, 31),
    out_dir=Path("./facturi")
)

# sau doar listeaza ID-urile documentelor din interval (fara download)
ids = e.getDocumentIdsInRange(start=date(2025, 10, 1), end=date(2025, 10, 31))
print(ids)
```

## **Bune practici**

- Sesiuni securizate: stocați `PHPSESSID` și alte date sensibile ale sesiunii
    în afara controlului sursei și încărcați‑le la runtime (de exemplu din mediu,
    un manager de secrete sau un depozit local criptat).
- Tratamente de eroare: multe metode au încredere în forma răspunsului de la
    endpoint. Înveliți apelurile în `try/except` și validați structura datelor înainte de utilizare.
- Rate limiting & retry: `RequestManager` reduce `allowreq` la fiecare apel;
    adăugați logică de retry/backoff și respectați politicile de utilizare ale serviciului remote.
- Testare & mocking: la scrierea testelor, mock‑uiți `requests.post` și
    `requests.get` și assertați payload‑urile și headerele trimise.

## **Note pentru dezvoltare**

- Logging: modulul configurează un nivel TRACE personalizat pentru diagnosticare
    foarte detaliată. Folosiți `Ebloky(verbose=2)` sau `Logger` pentru a activa TRACE.
- Matricea endpoint‑urilor: pentru a adăuga sau modifica comportamentul unui endpoint,
    actualizați `RequestManager.forgeRequest()` unde cheile serviciilor sunt mapate la
    `url`, `payload`, `params` și tipul `output`.

## **Licență**
- Acest proiect este licențiat sub MIT License. Vezi fișierul `LICENSE` pentru detalii.

## **Declarație răspundere**
- Acest software este furnizat "așa cum este", fără garanții de niciun fel. Autorii și contribuabilii nu sunt responsabili pentru daunele ce pot rezulta din utilizare.

## Notă de utilizare corectă și educațională
- Documentația API-ului e-bloc.ro și exemplele din acest repository au fost
  întocmite exclusiv în **scopuri educaționale** și pentru a demonstra cum se poate
  interacționa cu platforma e-bloc. Nu s-a încercat ocolirea protecțiilor,
  vătămarea serviciului sau încălcarea drepturilor. Toate informațiile sunt
  obținute din interfața publică și sunt prezentate în spiritul **utilizării corecte (fair use)**. Autorul declină orice intenție sau răspundere pentru utilizarea
  abuzivă și urmărește să fie exonerat de orice pretenții legale sau etice legate
  de aceste materiale.
