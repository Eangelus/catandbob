# Cat & Bob — KI-Agentenplattform mit Freigabe-Gate

**Cat plant, Bob baut, und dazwischen entscheiden feste Regeln, ob ein Mensch freigeben muss.**

[![CI der Mini-Demo](https://github.com/Eangelus/catandbob/actions/workflows/ci.yml/badge.svg)](https://github.com/Eangelus/catandbob/actions/workflows/ci.yml)

[Live-System](https://catandbob.de) · [Lauffähige Demo](demo/) · [Architektur-Deep-Dive](DEEP-DIVE.md) · [Kontakt](#kontakt)

Cat & Bob führt von der Anforderung über die Planung bis zum getesteten Ergebnis. Das Produkt
entwickle und betreibe ich als Eigenprojekt. Der Produktivcode ist privat; hier liegen eine
Projektübersicht, ausgewählte Code-Auszüge und eine eigenständige, testbare Demo.

![Cat fragt die Anforderungen für einen Workflow ab, rechts die Felder des Lastenhefts](docs/cat-workflow.png)

*Screenshot der Anwendung: Cat fragt die Anforderungen ab, rechts stehen die Felder des Lastenhefts.*

## In Kürze

| | |
|---|---|
| **Problem** | KI-generierter Code ist schnell da, aber schwer zu kontrollieren: Wer hat was entschieden, und warum? |
| **Lösung** | Planung und Ausführung sind getrennt, dazwischen liegt eine regelbasierte Risikoeinstufung (R0–R4) |
| **Technik** | Python, FastAPI, React, Vite, Redis, Docker, Ollama |
| **KI** | lokales Sprachmodell; externe Endpunkte sind ohne ausdrückliches Opt-in gesperrt |
| **Tests** | über 11.600 Testfunktionen im privaten Repository (Oktober 2026) |
| **Betrieb** | Docker-Deployment auf eigenem Server, live unter [catandbob.de](https://catandbob.de) |

## Architektur

```mermaid
flowchart LR
    A[Anforderung] --> B[Cat: Lastenheft und Plan]
    B --> C{Risikoeinstufung R0–R4}
    C -->|niedriges Risiko| E[Bob: Code und Tests]
    C -->|erhöhtes Risiko| D[Aufsicht oder menschliche Freigabe]
    D -->|freigegeben| E
    D -->|abgelehnt| F[Gestoppt]
    E --> G[Isolierte Ausführung in Docker]
    G --> H[Getestetes Ergebnis]
```

- **Cat** erstellt Lastenhefte und Pläne, aber keinen Code.
- **Bob** generiert Code, schreibt Tests und führt sie in isolierten Docker-Containern aus.
- **Das Gate** entscheidet nach festen Regeln, wie viel Aufsicht nötig ist.
- **Ein Agenten-Gedächtnis** (SQLite und Embeddings) stellt frühere Erfahrungen bereit.

## Code zum Nachprüfen

Die [Mini-Demo](demo/) setzt das Freigabe-Muster neu und in klein um. Ein Ausschnitt der
Risikoregeln:

```python
if task.touches_production_data and not task.reversible:
    return RiskLevel.R4          # harter Ausschluss, keine Abwägung

level = RiskLevel.R0
if not task.has_tests:
    level = RiskLevel(min(level + 1, RiskLevel.R4))
if task.touches_billing:
    level = RiskLevel(min(level + 2, RiskLevel.R4))
```

Daran lässt sich prüfen:

- **Deterministisch:** Gleiche Eingaben ergeben dieselbe Risikostufe.
- **Die Freigabe gehört zum Plan:** Der Executor lehnt eine Freigabe ab, die für einen anderen Plan
  erteilt wurde. Pläne und Entscheidungen sind unveränderlich.
- **Auch das Blockieren wird protokolliert:** Jede verweigerte Ausführung erzeugt einen Audit-Eintrag.

```bash
git clone https://github.com/Eangelus/catandbob.git
cd catandbob/demo
pip install pytest
python -m pytest -v
```

Wie der Produktivcode Tools einbindet und absichert, zeigt der [Deep Dive](DEEP-DIVE.md).

## Was hier belegt ist und was nicht

- **Öffentlich prüfbar:** die Demo mit Tests und CI sowie das Live-System.
- **Von außen nicht prüfbar:** Angaben zum privaten Repository, etwa die Zahl der Tests.
- **Nicht behauptet:** Zertifizierungen, externe Audits oder Kundenzahlen. Die Plattform orientiert
  sich an ISO 9001, ISO/IEC 27001 und ISO/IEC 12207, ist danach aber nicht zertifiziert.

## Entstehung

Cat & Bob ist KI-gestützt entwickelt (Claude von Anthropic). Ein großer Teil der Commits im privaten
Repository nennt Claude als Co-Autor.

## Kontakt

**Thomas Bernecker**, Fachinformatiker für Anwendungsentwicklung (IHK)

[bernecker.thomas@gmx.de](mailto:bernecker.thomas@gmx.de) ·
[LinkedIn](https://www.linkedin.com/in/thomas-bernecker) ·
[GitHub-Profil](https://github.com/Eangelus)

---

**Lizenz:** Texte, Grafiken und Code-Auszüge: © 2026 Thomas Bernecker, alle Rechte vorbehalten.
Ausgenommen ist der Ordner [`demo/`](demo/), der unter der [MIT-Lizenz](demo/LICENSE) steht.
