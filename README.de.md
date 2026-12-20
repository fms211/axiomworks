![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

Mit AxiomWorks erstellst du in Codex Anleitungen, die sich Schritt für Schritt ausführen und anhand von Quellcode, Hardwaredaten und Lernzielen prüfen lassen. Das Werkzeug eignet sich für Software, Hardware, Robotikunterricht sowie API- und SDK-Dokumentation.

Diese Entwicklungsversion läuft direkt im lokalen Quellverzeichnis `axiomworks`. Für die Offline-Beispiele genügen Python ab Version 3.11 und die Standardbibliothek. Ein Konto oder Zugangsdaten sind dafür nicht erforderlich.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## Im Repository ausprobieren

Führe die Befehle im Stammverzeichnis des Repositorys aus. Das Beispiel verwendet ein fiktives Sensor-SDK.

```sh
python tools/aw.py doctor
python tools/aw.py plan "Erste Messung in der SDK-Kurzanleitung prüfen" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` prüft die Umgebung. `plan` erstellt lokal einen Arbeitsplan für ein Kapitel. Übergib den Plan zusammen mit den Unterlagen an Codex, um die Arbeit zu starten. Öffne nach `demo` die Prüfseite `output/demo/review.html`. Mit `verify` prüfst du das Repository.

`demo` lädt immer den [Kestrel-Beispielbericht](examples/review.json). Wähle einen Eintrag, ergänze eine Notiz und klicke auf „导出决策“, um die Entscheidungen als JSON-Datei zu speichern.

![Offline-Prüfansicht auf Chinesisch](assets/review.png)

**Lokale Beispiele** · [Empfangsrate messen](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [Zweisprachige Komponenten](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [Wartung](CONTRIBUTING.md)

## Das passende Szenario wählen

| Szenario | Beispiel für eine neue Aufgabe in Codex |
| --- | --- |
| **S1** Neu erstellen | `$axiomworks Entwirf anhand der Spezifikation des simulierten Sensors eine Unterrichtseinheit mit einem erwarteten Messwert und einer Übung zum Verbindungsfehler.` |
| **S2** Produktreihe erweitern | `$axiomworks Vergleiche die beiden Versionen der Lernplatine. Fasse die gemeinsamen Schritte zusammen und beschreibe den Adapter für Version B.` |
| **S3** Vorhandenes verbessern | `$axiomworks Gleiche die Kurzanleitung mit dem SDK-Quellcode ab. Ändere nur den Abschnitt zur ersten Messung und belege jede Korrektur.` |

Für eine gezielte SDK-Prüfung genügt `$sdk-documentation-expert Prüfe die Importpfade und den Rückgabetyp des Beispiels am angegebenen Quellstand. Kennzeichne die noch zu testenden Schritte.`

| Einstellung | Auswahl |
| --- | --- |
| Zusammenarbeit | **I** gemeinsam erarbeiten · **II** an Meilensteinen prüfen · **III** im vereinbarten Rahmen selbstständig arbeiten |
| Recherche | **A** nach Bedarf · **B** repräsentative Quellen · **C** vertiefte Recherche |
| Technische Grundlage | **T1** Unterlagen · **T2** Quellcode · **T3** Arbeitsergebnisse und genehmigte Prüfungen |
| Textarbeit | **W1** formatieren · **W2** sprachlich überarbeiten · **W3** ergänzen · **W4** neu gliedern · **W5** von Grund auf neu entwickeln |
| Darstellung | **V1** Beschriftungen · **V2** technische Zeichnungen · **V3** Animation · **V4** Interaktion · **V5** Simulation |

## Aufgabenverteilung im Team

Der übergeordnete Skill `$axiomworks` (CORE) wählt aus 18 Fachskills in sechs Gruppen. Zu den 16 Rollen gehören die Koordination A00 und die Fachrollen A01-A15. A14 prüft die Schritte aus Sicht der Zielgruppe, A15 übernimmt die Schlussprüfung. Die Hostumgebung bestimmt, wie viele Rollen gleichzeitig arbeiten können.

| Gruppe | Typisches Ergebnis |
| --- | --- |
| A · Recherche | Quellenverzeichnis mit Versionsstand und Belegen für einzelne Aussagen |
| B · Technik | Geprüfte Funktionssignaturen, Schnittstellen und Hardwareanforderungen |
| C · Text und Lehre | Anleitungen, Übungen und erwartete Ergebnisse |
| D · Grafiken und Frontend | Beschriftete Zeichnungen oder eine interaktive Erklärung |
| E · Qualität | Testprotokoll aus Lesersicht und offene Nachprüfungen |
| F · Wissen, Übergabe und Bericht | Freigegebene Dateien, Änderungsübersicht und Eintrag in der Wissensdatenbank |

## In Codex installieren

### Im Testverzeichnis üben

Prüfe erst die vorgesehenen Pfade, installiere dann in einem eigenen Verzeichnis und kontrolliere den Status.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

Nach einer vollständigen Einzelinstallation zeigt der Status beide Gruppen mit jeweils null Konflikten an.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

Probiere die folgenden Aktionen einzeln aus. Für die Wiederherstellung brauchst du eine frühere Version. Bei unveränderter Version und identischem Inhalt erzeugt ein erneutes `upgrade` keinen neuen Wiederherstellungspunkt.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### Für das eigene Benutzerkonto installieren

Ohne `--home` verwendet das Installationsprogramm dein Benutzerverzeichnis. Standardmäßig landen 19 Skills in `~/.agents/skills/` und 15 Fachrollen in `~/.codex/agents/`. Prüfe vor der Installation den Plan.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### Lokales Plugin verwenden

Wähle für die Skills entweder die Einzelinstallation oder das Plugin. Registriere mit einer Codex CLI mit Plugin-Unterstützung den [lokalen Katalog](.agents/plugins/marketplace.json), installiere das Plugin und ergänze die Rollen separat.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

Für einzeln installierte Skills verwendest du `$axiomworks` oder `$sdk-documentation-expert`. Beim Plugin wählst du **AxiomWorks** im Auswahlmenü oder verwendest `$axiomworks:axiomworks` bzw. `$axiomworks:sdk-documentation-expert`.

## Die erste Aufgabe starten

Öffne eine neue Aufgabe in Codex. Nenne die Eingabepfade, die Produktversion, die Zielgruppe, die erlaubten Änderungen und ein prüfbares Ergebnis. Das Beispiel nutzt den einzeln installierten Skill.

> $axiomworks Vergleiche die beiden Versionen aus examples/mica/request.md. Erkläre, warum die Messwerte um den Faktor zehn abweichen, und nenne einen Befehl zur Prüfung der Korrektur.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## Abnahme und Archivierung

1. Lass A14 die Schritte in einer frischen Umgebung ausführen. Halte Umgebung, Soll- und Ist-Ergebnis sowie die Belege für jede Prüfung fest.
2. A15 prüft Versionskonflikte und offene Punkte. Führe nach Korrekturen die betroffenen Beispiele und `python tools/aw.py verify` erneut aus. Der Offline-Durchlauf verwendet Beispieldaten. Dokumentiere Tests an realen Geräten getrennt.
3. Archiviere die freigegebenen Dateien samt Quellen, Prüfprotokoll und Versionsstand. SiYuan ist optional. Die zuständige Person aktiviert den Zugriff, prüft Ziel und Berechtigungen und liest den Eintrag zur Kontrolle erneut aus. Schreibvorgänge und Veröffentlichungen erfordern eine Freigabe.

## Aktualisieren, wiederherstellen und deinstallieren

Prüfe vor Änderungen den `status`. Wechsle für ein Update in das Quellverzeichnis der gewünschten Version und prüfe `plan`, bevor du `upgrade` ausführst. Mit `rollback` stellst du den vorherigen Stand wieder her, mit `uninstall` entfernst du die Installation. Führe jeweils nur den benötigten Befehl aus.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

Kontrolliere danach den `status` und öffne eine neue Codex-Aufgabe. Für ein Plugin-Update aktualisierst du in Codex die lokale Quelle und installierst das Plugin erneut. Entferne es mit `codex plugin remove axiomworks@axiomworks-local`. Verwende für die separat installierten Rollen `--only agents`.
