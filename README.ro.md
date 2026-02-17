# ebloky

[![en](https://img.shields.io/badge/lang-en-blue.svg)](README.md)

Modul python pentru interacțiunea cu platforma e-bloc (e-bloc.ro).

## **Cuprins**

- **Prezentare generală**: scurtă descriere și scop
- **Pornire rapidă**: exemplu minim de utilizare pentru `Ebloky`
- **Arhitectură**: componente principale și responsabilități
- **Detalii de implementare**: elemente interne importante și decizii de proiectare
- **Utilizare**: exemplu de cod și apeluri uzuale
- **Bune practici**: recomandări pentru utilizare sigură
- **Licență**: licența MIT și răspundere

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

## **Mulțumiri speciale**
- https://github.com/Ovi/DummyJSON Pentru date de test JSON

## **Declarație / Fără răspundere**
- Acest software este furnizat "așa cum este", fără garanții de niciun fel. Autorii și contribuabilii nu sunt responsabili pentru daunele ce pot rezulta din utilizare.
