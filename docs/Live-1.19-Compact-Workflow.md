# Live 1.19 Kompakt – UI-Korrektur
Basis: Live 1.19, GitHub main 3cc7c0ac3b607f0b7a5f730f1827d526b78784b6. Technische Release-Revision 20 (Versionsname Live 1.19 beibehalten, damit bestehende Updateprüfung kompatibel bleibt).
- Großes Zwischenpanel aus der Timeline entfernt. Ein einzelner Schnittwerkzeuge-Knopf in der vorhandenen Toolbar öffnet einen begrenzten, scrollbaren Dialog. Geschlossen nimmt der Dialog null Layoutfläche ein.
- Ampelstatus im Knopf, ausführlicher Sicherungsstatus im Dialog. Unveränderte Konflikt- und Wiederherstellungssperren.
- Clip-Auswahl, Sicherung, benannte Versionen, Vorlagen und Tracking weiterhin erreichbar. Version und Tracking schließen das Dialogfenster bei Übernahme bzw. Wechsel zum Werkzeug.
- Tests: Node-Regressionen, Event-Transfer-Backend, vollständiger echter Chromium-Workflow mit generierten Videos, Projektsicherung, Tracking, Versionskopie, Konfliktschutz, Neuladen und zusätzlicher Desktop-Test 1366x768: identische Timeline-Position und Maße beim Öffnen und Schließen nach Scrollpositionierung.
- Exportblöcke 4, 56, 65 und Master-Checkliste byteidentisch. Keine Datenbankänderung, neue Dienste oder Cloud-Aufrufe.
