# Live 1.18 – Smart Dashboard (Stufe 4)
27.12.2026 · Basis: GitHub main 1f346db60bedd09c8bc1368b2c8bf106425ec5d4 (Live 1.17).

## Sechs Erweiterungen
1. Aufklappbare Benachrichtigungszentrale bündelt ungelesene Transfer-Videos und Speicherwarnungen. Das Briefsymbol öffnet unverändert den geschützten Posteingang. Bestehende authentifizierte Abfrage und Lesestatus werden weiterverwendet.
2. Letzte vier Uploads, zeitlich sortiert aus der bereits geladenen Team-Cloud-Medienliste und dem geschützten Transfer-Status. Visuelle Mediensymbole und bereits im Browser vorhandene private Cloud-JPEGs; kein neuer Thumbnail-Request oder automatischer Videoabruf. Transfer öffnet den geschützten Posteingang. Abgemeldet keine fremden Mediendaten.
3. Aktive Veranstaltung zeigt das Event des aktuellen Schnitts beziehungsweise die bewusst ausgewählte Veranstaltung. Ohne Zuordnung klare Leermeldung. Direkter Eventzugriff.
4. Bestehender Schnellzugriff auf jüngstes Schnittprojekt bleibt erhalten, weitere vier lokale Projekte sind direkt öffnbar, mit vorhandenen Vorschaubildern und erhaltenem Aufklappzustand.
5. Warnungen bei 80 %, kritisch bei 90 % des jeweiligen Budgets, Team Cloud einschließlich Reservierungen. Transfer warnt bei maximal zwei freien Plätzen. Unbekannte Werte werden nicht als null belegt dargestellt.
6. Aktuelle Cloud-Uploadphasen (Reservierung, Übertragung, Speichern/Abgleich), laufende lokale Uploadwarteschlange und tatsächlicher Exportfortschritt aus dem bestehenden Renderer. Indeterminate Balken für Uploads ohne Bytefortschritt; keine erfundenen Prozentwerte. Es werden nur in dieser Studio-Sitzung beobachtbare Vorgänge angezeigt, keine externen Geräte oder fremden Gast-Uploads in Echtzeit.

## Kosten, Schutz, Bestand
Kein neuer Dienst, keine neue Netzwerkabfrage, kein Schemawechsel, keine automatische Übertragung. Gastseite, Cache-Bereinigungsseite, 192-Punkte-Masterdatei (Blob 930c246273fecba61450afeacc325c39478d59bb) und Exportcode unverändert. Kontogebundene Dashboard-Transferdaten ausschließlich flüchtig im Speicher, keine Zugangstoken, keine signierten URLs, keine privaten Videodaten im Dashboard. Garantierte Kostenfreiheit externer Dienstleister außerhalb ihrer Gratisgrenzen wird nicht versprochen; vorhandene Limits bleiben unverändert.

## Prüfungen
8 Node-Regressionen, Event-Transfer-Backend-Test, Chromium Smart Media, Gastzustimmung (2 Pflichtfelder), Smart Transfer inklusive echter lokaler WebM-Ausgabe. Erweiterte Browser-Assertions: geschützter Uploadstatus, tatsächlicher Upload-/Exportstatus und Abschluss, Eventanzeige, Cloud- und Transfer-Upload-Einträge, kritische Reservierung und lokale Speicherwarnung, Klappzustand, Rückgang der Warnungen. Cloud- und Transfer-API im Integrationstest simuliert, keine produktiven Downloads/Uploads/Löschungen. Original-Masterliste byteidentisch; nicht alle 192 Punkte einzeln praktisch erneut abgenommen. Exportblöcke 4, 56, 65 byteidentisch; nur 4 bestehende UI/Cloud/Versions-Skriptblöcke geändert, ein neuer Dashboard-Skriptblock.
