# Live 1.2 — Authentication & Password Recovery

Basis: 9d43420124e32e8361b118796182933a062a9e61 (Live 1.1), SHA-256 798cbdf9941dc66b5352e5507e43c382047519ea6cf2bc061e7993f6e92dace9.

- Passwort vergessen in der Team-Anmeldung; kanonische HTTPS-Weiterleitung zur bestehenden Pages-Adresse.
- Supabase PASSWORD_RECOVERY-Ereignis, serverseitig überprüfte Benutzeridentität, Passwortbestätigung, mindestens 12 Zeichen, lokale Abmeldung nach Abschluss oder Abbruch.
- Keine Änderung an Exportengine, Medien-, Projekt- oder Datenbankschema.
- 113 Skripte syntaktisch geprüft. Funktionstest: `node tests/recovery.test.cjs` (simulierter Auth-Client). Positiv: Anfrage, Redirect, Passwortgleichheit, Update, Abmeldung, ungültige Sitzung.
- Lokaler Browser nicht ausführbar (Chromium-Binärdatei fehlt). Ein echter E-Mail-Durchlauf und Export-Regressionstest bleiben offen. Supabase-Projekt ACTIVE_HEALTHY; veröffentlichbarer Schlüssel stimmt überein. Warnung: Leaked Password Protection deaktiviert; keine kostenpflichtige Änderung vorgenommen.

## Praxistest
1. Offizielle Pages-Adresse öffnen, Team Cloud → Teamzugang → Passwort vergessen.
2. Eigene Team-Adresse eingeben → Link anfordern. E-Mail und Spam prüfen.
3. Link öffnen. Dialog „Passwort wiederherstellen“ muss automatisch erscheinen.
4. Neues eindeutiges Passwort zweimal eintragen und speichern. Fenster schließen; erneut anmelden.
5. Team Cloud und einen vorhandenen Schnitt öffnen, kurzen Probeexport erstellen.

Phase 31 erst nach erfolgreicher Live-Validierung.
