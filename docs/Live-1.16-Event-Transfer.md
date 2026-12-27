# Phoenix Flames Studio Live 1.16 – Event Transfer
Stand: 27.12.2026. Aufbauend auf Live 1.15.

## Lieferumfang
- Individuelle private Gast-QR-Links je Veranstaltung; 7 Tage Standard, 1–30 Tage einstellbar.
- Verwaltung aktiver, abgelaufener und deaktivierter Annahmen; einzelne Annahmen schließen.
- Automatische Zuordnung eingehender Medien zur Veranstaltung, Filter im Posteingang; Übernahme in Schnittstudio und optional Team Cloud mit Veranstaltungsbezug.
- PNG-Download des gebrandeten QR-Codes mit Veranstaltung und Frist.
- Bestehender Gastlink und alte Transfers behalten ihre Gültigkeit und ihren Zugriffsschutz.

## Betrieb und Grenzen
Alle Veranstaltungen teilen das bestehende Transferbudget: insgesamt 10 Clips / 150 MB, maximal 45 MB pro Clip. Die atomare Reservierung schützt auch bei gleichzeitigen Uploads. Maximal 100 zusätzliche Veranstaltungen; keine neue kostenpflichtige Infrastruktur. Deaktivierung und Ablauf stoppen weitere Annahmen, löschen jedoch keine empfangenen Medien. Reservierungen bleiben konservativ bestehen, auch wenn Dateien außerhalb des Studios entfernt werden. Medien werden nicht automatisch gelöscht. Neuer Gastlink ist ein geheimer Zugang zur jeweiligen Annahme, nicht zum Posteingang.

## Nachweise
- SQL-Migration und transaktionale Datenbanktests (Rollback): Kontingent, getrennte Events, Ablauf, deaktivierte Events, Retry, RLS und RPC-Zugriff.
- Edge-Funktion: automatisierte Tests mit nachgebildetem Storage/DB; Live-Backend Version 8, bestehende Eigentümer- und Gastkonfiguration beibehalten; temporärer Live-Gastlink zeigte das gemeinsame Kontingent und wurde anschließend rückstandsfrei entfernt. Kein echter Gastclip hochgeladen.
- Chromium-Regression: Event erstellen, PNG speichern, deaktivieren, Gruppierung, Filter, Gastansicht, geschützte Vorschau, Import und Eventzuordnung, optionale Cloud-Übernahme (API simuliert), Duplikatschutz und echte lokale WebM-Ausgabe.
- Master-Checkliste bleibt byteidentisch. Exportfunktionen/Renderer bleiben unverändert; die gesamte Liste der 192 Punkte wurde nicht einzeln erneut praktisch abgenommen.
- Acht bestehende Node-Regressionen, zusätzliche Edge-Tests und JavaScript-Syntaxprüfung.

## Veröffentlichung/Rückfall
Die additive SQL-Migration und die Edge-Funktion sind vor dem Frontend bereitzustellen. Das Edge-Template enthält keine vertraulichen Gast- oder Eigentümerwerte; bestehende private Konfiguration bei einem Deployment sicher wiederverwenden. Bei Frontend-Rückfall auf Live 1.15 Backend v8 beibehalten (alte API abwärtskompatibel); neue Events und deren Daten nicht entfernen. Live 1.15 kann neue Event-Einträge nicht verwalten.

## Oberflächen-Nachtrag: kompakte Gastfreigabe
- Zwei Pflichtkästchen: Alters-/Rechtebestätigung und Nutzungsfreigabe gemeinsam; Einwilligung zur Verarbeitung der Einsendung separat.
- Die zusätzliche persönliche Bild-/Stimmfreigabe bleibt ausdrücklich freiwillig, separat per Schaltfläche und standardmäßig aus. Neue Dateiauswahl und erfolgreiche Übertragung setzen sie zurück.
- Vollständige Bedingungen, Versionskennung und Backend-Flags bleiben erhalten. Die Gast-Oberfläche wurde mit abgefangenen Testrequests geprüft (beide Pflichtbestätigungen, optional Ja/Nein, Reset, Detailtexte). Kein Live-Upload.
