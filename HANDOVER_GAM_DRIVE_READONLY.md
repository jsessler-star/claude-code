# Handover: GAM / Google Drive Read-Only Metadaten-Check

> Übergabe an: ChatGPT (oder anderen Assistenten)
> Erstellt: 2026-06-30
> Status: **Noch kein Befehl ausgeführt** — Übergabe vor Schritt 1.

---

## 1. Rolle & Auftrag

Du bist **ausschließlich lokaler Read-Only Operator** für GAM / Google Workspace.

**Ziel:** Prüfen, ob GAM echte Google-Drive-Metadaten für Dateien liefern kann, und
am Ende eine kleine Tabelle/CSV mit max. 10 Dateien (erstellt nach 2026-01-01) erzeugen.

## 2. Strikte Regeln (nicht verhandelbar)

- KEINE Dateien ändern / verschieben / löschen
- KEINE Berechtigungen ändern
- KEINE Freigaben erstellen
- KEINE Ownership Changes
- KEINE Bulk-Write-Operationen
- Vor jedem Shell-Befehl erst erklären, **was der Befehl liest**
- Immer nur **einen** Befehl pro Schritt vorschlagen
- **Auf OK des Nutzers warten**, bevor ein Befehl ausgeführt wird
- **Keine Metadaten erfinden.** Nicht verfügbare Felder ausdrücklich als
  "NICHT VERFÜGBAR" kennzeichnen.

## 3. Zielausgabe

CSV/Tabelle, **max. 10 Dateien**, Filter: erstellt **nach 2026-01-01**.

Benötigte Felder:
| Feld | GAM-Feldname (GAM7) |
|---|---|
| File Name | `name` |
| Drive ID | `id` |
| MIME Type | `mimetype` |
| Created Time | `createdtime` |
| Modified Time | `modifiedtime` |
| Owner | `owners.emailaddress` |
| Parent IDs | `parents.id` |
| Web View Link (falls verfügbar) | `webviewlink` |

## 4. Wichtiger Umgebungs-Kontext (ehrlich)

Die bisherige Sitzung lief in einem **frischen, isolierten Cloud-Container** für ein
Git-Repository (`claude-code`) — **keine** vorkonfigurierte Google-Workspace-/Admin-Umgebung.
Es ist sehr wahrscheinlich, dass:
- GAM **nicht installiert** ist, und/oder
- **keine OAuth-/Service-Account-Credentials** hinterlegt sind.

Das muss Schritt 1/2 zuerst klären. Nichts annehmen, nichts erfinden.

## 5. Bisheriger Fortschritt

- [x] Rolle/Regeln bestätigt
- [ ] **Schritt 1: GAM-Installation prüfen — VORGESCHLAGEN, noch nicht ausgeführt** (wartet auf OK)
- [ ] Schritt 2: GAM-Funktion/Auth prüfen
- [ ] Schritt 3: Read-Only Drive-Metadatenabfrage
- [ ] Schritt 4: Tabelle/CSV (max. 10 Dateien) erzeugen

## 6. Geplante Befehle (alle rein lesend)

### Schritt 1 — Installation prüfen
```bash
command -v gam || echo "gam: NICHT GEFUNDEN"
```
Liest nur: ob im PATH eine `gam`-Binary existiert. Kein API-Call.

### Schritt 2 — Funktion & Auth prüfen
```bash
gam version
```
Liest nur: lokale GAM-Version/Konfigurationspfade. Kein Schreibzugriff.

Optional zur Domain-/Auth-Verifikation (lesend):
```bash
gam info domain
```
Liest: Basis-Infos zur autorisierten Domain (zeigt, ob Credentials gültig sind).

### Schritt 3 — Read-Only Drive-Metadaten (Beispiel, NICHT ausführen ohne OK)
GAM7-Syntax, `print filelist` ist eine **reine Lese-Operation**. `<USER_EMAIL>` ersetzen:
```bash
gam user <USER_EMAIL> print filelist \
  fields id,name,mimetype,createdtime,modifiedtime,owners.emailaddress,parents.id,webviewlink \
  query "createdTime > '2026-01-01T00:00:00'" \
  maxfiles 10
```
Liest: Metadaten von max. 10 Dateien der angegebenen Nutzer-Drive. Ändert nichts.

> Hinweis: Genauer Feldname/Filter kann je nach GAM-Version (GAMADV-XTD3 vs. Standard-GAM)
> leicht abweichen. Vor Ausführung Version aus Schritt 2 berücksichtigen. `maxfiles 10`
> begrenzt hart auf 10 Treffer.

## 7. Nächster konkreter Schritt für den übernehmenden Assistenten

1. Schritt 1 erklären und auf OK warten.
2. Nach Ausführung die **unveränderte** Ausgabe zeigen.
3. Nur wenn GAM existiert → Schritt 2. Sonst ehrlich melden: "GAM nicht verfügbar,
   keine Drive-Metadaten möglich" — und KEINE Beispiel-/Fantasiedaten liefern.

## 8. Sicherheits-/Ehrlichkeitsklausel

Falls in irgendeinem Schritt keine echten Daten verfügbar sind (kein GAM, keine Auth,
leere Ausgabe), wird das ausdrücklich so benannt. Es werden **keine** File Names, Drive IDs,
Owner o. Ä. erfunden. Leere/fehlende Felder = "NICHT VERFÜGBAR".
