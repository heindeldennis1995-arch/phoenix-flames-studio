# V1.1 Teilintegration – 26.12.2026

FreeCut commit 5ceeeb388eef5423640b7db157706274bf1b8165. Vier originale Easing-Funktionen aus src/shared/utils/easing.ts transpiliert und in bestehendes V1.0-Vorschaulabor eingebunden. MIT-Hinweis eingebettet. Keine Projekt-/Exportintegration.

105 nichtleere Skripte mit node --check geprüft; 104 ursprüngliche Skriptblöcke unverändert, ein Laborblock geändert. 22 assertions passed. Keine Browser-, GPU-, Cloud- oder Exporttests. Keine produktiven Änderungen.

Original SHA256: 821555178f68644488d5a0088d7c7031c79528d3352cc5efa368afd9d72b948a
Preview SHA256: c5a443272eb14d3693dbb0f82c90b96a6f9579454ac664c1f86b7008c8ad344a

# Phoenix Flames Master-Checkliste - OpenCut Integration 1.0

Historische V0.8-Masterliste wird unten byteidentisch erhalten. Neue Aufgaben sind separate Erweiterungen, keine Aenderung an den 78 bisherigen Aufgaben.

# Phoenix Flames · OpenCut Integration V1.0
Stand: 26.12.2026 · Entwicklungsstand (lokal, keine produktive Freigabe)

## Grundlage und Lizenz
- Tatsächlicher Phoenix-Flames-Editor Hybrid Storage V0.8, SHA-256 `704d7d8058cdd608973d53aba89a576010d46067635118be606beba90a64ffd3`.
- OpenCut hat einen Rewrite begonnen; analysiert wurde bewusst das tatsächlich zugängliche [OpenCut Classic](https://github.com/OpenCut-app/opencut-classic), dessen 21 konkrete Quell-/Dokumentdateien per GitHub gelesen wurden, inklusive der MIT-Lizenz. Kein vollständiger Git-Clone (TLS-Verifikation schlug fehl). Die Dateipfade, URLs und in GitHub bestätigten Blob-SHAs sind in `src/source-provenance.json` dokumentiert. Keine Aussage über die gesamte neue Rewrite-Engine.
- Eigenständige Implementierung, keine Kopie von OpenCut UI, Assets oder Quelltext. Originaler MIT-Hinweis in `src/OpenCut-MIT-LICENSE.txt`. Mediabunny ist eine separate Bibliothek unter MPL-2.0; Lizenzreferenz enthalten, Paket noch nicht integriert. Bei tatsächlicher Distribution separater MPL-Dateien bzw. Änderungen die Pflichten prüfen. Lokales FFmpeg ist ein vorhandenes Systemprogramm, dessen Lizenz vom Build abhängt (hier u.a. GPL/libx264); kein FFmpeg-Binary gebündelt.
- V0.8 bleibt vollständig erhalten: Entfernung eines neuen Blocks stellt exakt die Basisdatei wieder her. 104 alte Scriptblöcke sind byteidentisch, einschließlich eines leeren externen Script-Tags. 104 nichtleere Blöcke einschließlich des neuen Blocks syntaktisch geprüft.

## Vergleich der tatsächlichen Implementierungen
| Bereich | OpenCut Classic · Quellpfad | Phoenix V0.8 · bestehender Code | V1.0 Ergebnis |
|---|---|---|---|
| Timeline & Framegenauigkeit | `wasm/media-time.ts`, `timeline/pixel-utils.ts`, `timeline/controllers/seek-controller.ts`: integer ticks, Frame-Snap, Seek-Clamp | `pf214FrameIndex`, `pf2240Seek`, `pf216StepFrames`, `navigatePrecisely`: Sekunden, bestehender Index, Zeitstempel- und Seek-Prüfung | Neue reale Bildnummer-Navigation über vorhandene `navigatePrecisely`, diskretes Raster 120.000 Ticks/s, letzte gültige Frameposition, Clipgrenzen-Audit. Projekt-FPS wie bisher 24/30/60, zusätzliche Raten nur Kernrechnung. |
| Keyframes & Animation | `animation/interpolation.ts`, `animation/index.ts`, Timeline Manager: Kanäle, Zeitinterpolation, Bézier- und diskrete Segmente | `pf2244Transform`, `motionScale`, Textbewegung und Tracking: Transform- und Bewegungseffekte vorhanden | 2-Keyframe-Labor linear, smoothstep und hold; nur unabhängige Canvas-Testgrafik, noch kein echter Clip-Keyframe-Speicher oder Export. |
| GPU | `services/renderer/gpu-renderer.ts`, `canvas-renderer.ts`: lazy WASM-GPU, Texturen, Compositor, kontrollierter Fallback | V0.8 Farbrender-Pfad mit WebGL, Canvas, Decoder/Encoder-Grenzen, vorhandene Geräte-Diagnostik | Explizite WebCodecs-Abfrage H.264 4K quer/hoch bei 30/60 fps; WebGL2-Kontext und WebGPU-API-Vorprüfung. Keine neue GPU-Compositing-Engine, kein Hardwarebeweis. |
| Masken & Effekte | `masks/index.ts`, `effects/definitions/blur.ts`, `docs/effects-renderer.md`: Maskenregister, GPU-Feather/Blur | Transform, Framing, Tracking, Farbkorrektur und Effekte vorhanden | Weiche Radialmaske mit einstellbarer Feather-Breite im synthetischen Vorschau-Labor; keine Projektmaske, nicht exportiert. |
| Audio | `core/managers/audio-manager.ts`: AudioContext-basierter Scheduler, Zeitfenster, Sitzungswechsel, Mix | `pf224SyncAudio`, getrennte Audio-Tracks, `pf226AudioAlignment`, Offline-Audio-QC | 48-kHz-Sampleindex und Rasterdiagnose aus Frameposition; keine gemessene A/V-Synchronität, kein neuer Audiomixer. |
| Export | `core/managers/renderer-manager.ts`, `services/renderer/scene-exporter.ts`: canvas frames, Mediabunny MP4/WebM output, audio buffer, progress/cancel | V0.8 mit Präzisionsrender, Mux, QC, Checkpoints, vorhandener Exportauswahl 720p/1080p und 4K-Originalen | Kein Eingriff in Exportpfad. Neuer unabhängiger nativer FFmpeg-Referenzexport (lokales CLI) mit tatsächlichen 4K-MP4, Verifikation von Auflösung/Framezahl/Decodierbarkeit. WebCodecs Probe separat. |

## Zusätzliche GitHub-Projekte · Priorität
| Projekt | Lizenz laut geprüftem Repo/Datei | Nutzen für Phoenix | Integrationsentscheidung |
|---|---|---|---|
| [Mediabunny](https://github.com/Vanilagy/mediabunny) | MPL-2.0 (Lizenzdatei gelesen) | Container-, Codec- und Framezugriff im Browser, MP4/WebM; OpenCut SceneExporter nutzt es tatsächlich. | P1: getrennten Browser-Exportadapter entwickeln, nicht die stabile Engine ersetzen. 4K/Codec/Audiomix müssen auf Zielgerät verifiziert werden. |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Apache-2.0 | Pose-/Personerkennung, automatische Reels-Ausschnitte; bei Feuer, Dunkelheit und Verdeckung speziell evaluieren. | P2: Tracking-Labor mit echten freigegebenen Fire-Performance-Clips; Modell-Lizenz separat prüfen. |
| [tus-js-client](https://github.com/tus/tus-js-client) | MIT | Fortsetzbare Uploads; Supabase-Pfad prüfen, B2-Multipart ist nicht automatisch tus-kompatibel. | P2: Provideradapter mit Reservierung, Idempotenz, Quota und Retry. Kein Storage-Zuwachs ohne Freigabe. |
| [Uppy](https://github.com/transloadit/uppy) | MIT | Upload-Warteschlange und UI, modulare Backends inkl. tus. | P3: optional; nicht Uppy und tus separat redundant integrieren. |
| [PixiJS](https://github.com/pixijs/pixijs) | MIT | GPU-Compositing, Masken, Filter, Vorschau. | P2: GPU-Vorschau als separater Worker/Adapter, Canvas-Fallback und Pixelvergleich. |
| [Wavesurfer.js](https://github.com/katspaugh/wavesurfer.js) | BSD-3-Clause | Interaktive Wellenform, Regionen, Zeitmarken. | P3: Peak-Daten und Waveform-UI; bestehender Audio-Mix bleibt führend. |
| [Yjs](https://github.com/yjs/yjs) | MIT (LICENSE gelesen; GitHub-Classifier meldet NOASSERTION) | Gemeinsame Schnitt-Metadaten, Konfliktauflösung und Offline-Zustand. | P3: erst Schema, ACL, RLS/Supabase-Anbindung, Konfliktregeln; nie Videobytes im CRDT replizieren. |
| [ffmpeg.wasm](https://github.com/ffmpegwasm/ffmpeg.wasm) | Wrapper MIT, FFmpeg-Core/Codecs build-spezifisch (GPL/LGPL etc.) | Fallback-Transcode und Reparatur, optional Remux. | P3: wegen Speicher/CPU auf Mobilgeräten nicht als Standard-4K-Engine. Hier nativer FFmpeg-Nachweis, nicht WASM. |
| [TensorFlow.js Models](https://github.com/tensorflow/tfjs-models) | Apache-2.0 (Repo-Metadaten) | Optionale Alternative für Person/Objekt-Tracking. | Reserve, nicht parallel zu MediaPipe einbauen; Modell-Lizenz und Leistung prüfen. |

Bewertung: 9 Kandidaten; 8 README/Lizenz-Sammlungen geprüft, TensorFlow.js Models nur Repo-Metadaten. Keine dieser Bibliotheken ist bereits als lauffähiger Drittanbieter-Bundle im Editor installiert. Quellenstand: GitHub-Datei-Blob-SHAs; keine garantierte Vollständigkeit; Bibliotheken ohne Lizenzfreigabe nicht distributieren.

## 4K Native Referenz-Engine
`src/native_4k.py` verwendet eine lokal installierte FFmpeg-/ffprobe-CLI, H.264/libx264, AAC falls Quelle Audio hat, MP4, 24/30/60 fps, optional eine bereits fertige lokale Videodatei. Eingabe-Proportionen werden durch Skalieren/Padding bewahrt. Es ist **ein separater Transcode-/Referenzpfad**, keine Phoenix-Timeline-Renderengine und keine browserfähige Cloud-Engine. Hochskalierung erzeugt kein neues Bilddetail. Originale bleiben unverändert. Zwei künstliche stumme Testpattern wurden mit echter 4K-Rastergröße erzeugt, zusätzlich ein echter Transcode einer synthetischen 480 × 854-Quelle mit stummer AAC-Spur:
- Querformat 3840 × 2160, 30 fps, 30 Frames, 1 s, H.264 MP4, 8.861.407 Byte. Vollständig ohne gemeldeten Decodierfehler gelesen.
- Hochformat 2160 × 3840, 30 fps, 30 Frames, 1 s, H.264 MP4, 9.592.010 Byte. Vollständig ohne gemeldeten Decodierfehler gelesen.
- Hochformat 2160 × 3840 bei 60 fps, 60 Frames, 1 s, H.264 plus stille AAC-Spur (48 kHz), 6.014.215 Byte. Video 1,000 s, Audiostream 1,002 s; beide vollständig ohne gemeldeten Decodierfehler gelesen. Hochskalierung aus 480 × 854, kein natives 4K-Original und kein realer A/V-Sync-Test.
- Lange Realclips, echtes Tonmaterial, visuelle A/V-Synchronität, 4K/60 aus nativer 4K-Quelle, Browser, Gerätebeschleunigung, Speicherdruck und echte Projekt-Exporte nicht verifiziert.
- Referenzbefehle: `python src/native_4k.py output.mp4 --portrait --fps 30` (Testgrafik); `python src/native_4k.py output.mp4 --source fertiger_schnitt.mp4 --portrait --fps 30` (lokaler Transcode; eigener Eingabeclip, kein Projektimport). Zweiter Modus mit synthetischer Quelle und stiller AAC-Spur geprüft; keine realen Nutzerclips. Ausgabe darf nicht bereits existieren.

## Freigabekriterien V1.1 – Parallel 4K Export
1. Mediabunny separat versionieren und MPL-Pflichten beachten, lokal bundeln; keine dynamischen unkontrollierten CDN-Updates.
2. Adapter nimmt die tatsächlich gerenderten Phoenix-Frames aus bestehendem Compositor; Quell-PTS/Framezahl und Audio-Mix dürfen nicht neu geraten werden.
3. 4K landscape und portrait, 24/30/60 fps (60 nur wenn Gerät tatsächlich unterstützt). Gerätespezifische Codec-/Peak-Memory-Grenzen, Backpressure, Abbruch, Chunking, A/V-Sync.
4. 10 s synthetischer Test plus 60 s eigener Feuerclip mit Ton; ffprobe-Auflösung, Framezahl, PTS, A/V-Dauer, Farbmetadaten, vollständige Decodierung und visuelle Kontrolle. Wiederhole auf Android und Desktop.
5. Alte Exportengine als Standard und Fallback erhalten. Keine automatische Cloud-Aktivierung oder Zusatzkosten.
6. Erst danach Browser-4K-Export als experimentelle Funktion freigeben; Integration in normale UI erst nach Regression.

## Manuelle Prüfung des Editors (noch offen)
1. Neue HTML-Datei öffnen → Schnittstudio → eigenes lokales kurzes Video hinzufügen → in Timeline legen. Keine Team-Cloud-Anmeldung für diesen Test erforderlich.
2. Unter der vorhandenen Bild-Navigationsleiste `OpenCut Integration V1.0 · Frame & 4K Lab` aufklappen. Erwartet: isolierter Bereich, bisherige Bedienelemente unverändert.
3. Bildnummer 0 eingeben → `Zu Bild springen`. Erwartet: Timeline bei 0 s, bestätigte Navigation. Bei 30 fps Bild 15 → 0,500000 s. Über dem letzten gültigen Bild: Fehlermeldung. `Position prüfen` zeigt Bildnummer.
4. `Clipgrenzen & Audio-Raster prüfen` → Rasterabweichung je Clip und rechnerischer Sampleindex, keine gemessene Audiosynchronität.
5. `4K Hoch- und Querformat testen` → meldet Codec-Konfigurationsunterstützung oder Grund; keine 4K-Datei erstellt. Masken-/Keyframe-Vorschau bedienen, erwartet: Testgrafik wandert, Feather/Kurve ändert sich, Projekt bleibt unverändert.
6. Alten 1080p-Export wie gewohnt durchführen, MP4/WebM und Ton abspielen, Team Cloud separat im bestehenden Projekt prüfen. Keine Produktivdaten in dieser Entwicklungsprüfung geändert.

## Status
Kein Produktiv-Deployment. Zusätzlicher Cloud-Speicher weiterhin 0 Byte produktiv freigegeben. Keine laufenden Kosten ausgelöst. Master-Basis unverändert: 78 Aufgaben (21 erledigt, 55 teilweise, 2 offen), 14 historisch bestehende Vorschläge. OpenCut-Aufgaben sind neue separate Entwicklungs-Backlog-Einträge; keine stillschweigende Neubewertung.

## Automatische Testnachweise
- 10/10 neue Node-Kerntests (Präzisionsrechnung, Interpolation, Frame-/Audioindex, simulierte Navigationsschnittstelle, Encoder-Konfigurations-Testdouble).
- 14/14 erneute lokale HTTP-/SQLite-Regressionen V0.8; 7/7 Browser-Kern-Node-Tests V0.8; 11/11 V0.7-Modelltests.
- 3/3 separate native FFmpeg-Referenzdateien erzeugt, Auflösung und Framezahl mit ffprobe geprüft, vollständige Decodierung ohne gemeldeten Fehler; beim dritten Test Audio- und Video-Streams decodiert. Kein Benchmark der Browserengine.
- 104/104 nichtleere Scriptblöcke syntaktisch geprüft, alle 104 alten Scriptblöcke unverändert.
- Echter Chromium-Lauf nicht möglich: das Chromium-Executable fehlt hinter dem vorhandenen Launcher. Browser-UI, Exportregression und produktive Team Cloud daher nicht verifiziert.
- Testprotokolle und Hashes in src/, 3 MP4s im ZIP. 

## Neue Entwicklungsaufgaben (separat von 78 bestehenden)
- [ ] OC-01 Präzisionsnavigation: Live-Browsertest und Quellbild-PTS-Vergleich (Kern implementiert).
- [ ] OC-02 Keyframes: Persistenz, Editierbefehle, Undo/Redo und Exportintegration (Preview-Labor implementiert).
- [ ] OC-03 GPU-Compositor: PixiJS/WASM-Vergleich, Pixelgenauigkeit und Fallback.
- [ ] OC-04 Masken: echte Clipmasken, Feather, Renderparität und Tracking (Preview-Labor implementiert).
- [ ] OC-05 Audio: Scheduling und A/V-Driftmessung, bestehender Audio-Mix bleibt führend.
- [ ] OC-06 Mediabunny: separater 4K-Browseradapter, H.264/MP4 und WebM, Audio und Abbruch.
- [ ] OC-07 Nativer 4K-Pfad: Langclip, 60 fps, Audio und echtes Quellvideo (3 kurze synthetische Referenzen bestanden, inkl. 60 fps und stiller AAC-Spur).
- [ ] OC-08 MediaPipe: Feueraufnahmen, Dunkelheit, Verdeckung und Reels-Tracking.
- [ ] OC-09 tus/Uppy: Provider-Protokolle, Quota-Transaktionen, reale Abgleich-Tests.
- [ ] OC-10 Wavesurfer/Yjs: isolierte Waveform/Team-Review-Prototypen und Lizenz-/Sicherheitsprüfung.

---
## V0.8-Historie (unverändert)

# Hybrid Storage V0.8 – Provider Integration & Upload Reliability · 17.12.2026

**Entwicklungsfreigabe: lokal. Produktive Backblaze-Medienübertragung gesperrt; 0 Byte zusätzlich freigegeben.**

- Grundlage: tatsächliches V0.7-Prüfpaket, Editor und Masterliste, SHA-256 des Basis-Editors: 5113dca05a0c24a667a53ab8949bad51d58d3a6ea1b563c4bc38af03c11c181b. V0.8 ergänzt einen isolierten Browser-Laborblock; Entfernung stellt die V0.7 bytegenau her. 103 bestehende Scriptblöcke exakt erhalten (inkl. eines leeren), 103/103 nichtleere Editor-Blöcke syntaktisch geprüft. Bestehende Exportengine unverändert gegenüber V0.7; kein echter Exporttest in V0.8.
- Neues isoliertes Python-HTTP-Labor auf 127.0.0.1: zwei logische Provider-Testdoubles mit gemeinsamem SQLite-Backend (keine echten Supabase-/B2-APIs). Tatsächliche lokale Byteübertragung mit Teil- und Ganzdatei-SHA-256, persistente Quota-Reservierung, Idempotenz, Teilkonflikte, getrennte Provider-Commit-/ACK-Transaktionen, Abgleich, Download-Prüfung, Abbruch. Lokale Testdateien max. 4 MiB; die parallele Prüfung nutzt bewusst kleine Testquotas (2 × 131.143 Byte je Provider). Die Zahlen 900 MB / 9 GB im Modell sind Zielbudgets, keine Live-Nutzungswerte. Das Labor ist ausschließlich lokal und kein produktionsreifer Dienst.
- 14/14 echte lokale HTTP-/SQLite-Tests, unter anderem zwölf parallele Anfragen an getrennte SQLite-Verbindungen, davon genau zwei innerhalb des Testbudgets akzeptiert; Neustart des HTTP-Servers mit erneut geöffneter SQLite-Datei in demselben Testprozess; nach 503 bereits gespeicherter Teil korrekt abgeglichen; vollständig rückgelesene 131.143 Byte exakt gleich.
- Browserlabor neu: drei tatsächliche, künstlich erzeugte Testteile zu je 8 KiB, getrennte gespeicherte Teile und Bestätigungsjournal, Fehler-/Abgleich-/Retry-/Abbruch-Aktionen, bytegenauer Vergleich gegen synthetische Quelle. IndexedDB-Transaktionen implementiert, aber Browserintegration nicht verifiziert: Chromium-Start scheitert, da ausführbare Chromium-Datei fehlt. 7/7 Node-Tests des tatsächlichen Browser-Kerns bestanden; serialisierter Zustand statt echter Browser-Neustart. 11/11 historische V0.7-Modelltests erneut bestanden.
- Keine neuen produktiven Änderungen, keine Provider-Anfragen oder echte Cloud-Medien. Kontoweite B2-Nutzung, Caps, Transaktions-/Downloadschutz, PostgreSQL-Integration und vollständige Browser-/Editor-/Team-/Exportregression weiterhin offen. Kein neuer Kosten- oder Produktionsnachweis. Browser- und Server-Labor verwenden getrennte Testzustände.
- 78 Master-Aufgaben unverändert: 21 erledigt, 55 teilweise, 2 offen; 57 verbleibend, 14 Erweiterungsvorschläge. 0 neu abgeschlossen, 0 wiedereröffnet. Masterhistorie V0.7 byteidentisch erhalten.

## V0.8 Testnachweise

### Lokale HTTP-/SQLite-Prüfungen
- HTTP-Reservierung idempotent, Konflikt abgewiesen — bestanden
- Falscher Part-Hash abgewiesen — bestanden
- Falsche Part-Länge abgewiesen — bestanden
- Echte Bytes gespeichert trotz verlorener HTTP-Bestätigung — bestanden
- Server-Neustart erhält Provider-Teil und Journal — bestanden
- Abgleich und wiederholter Teil ohne Duplikat — bestanden
- Abweichender bereits gespeicherter Teil blockiert — bestanden
- Vollständiger Upload und Rücklesen byteidentisch, SHA-256 — bestanden
- Abgeschlossener Auftrag gegen Änderungen geschützt — bestanden
- 12 parallele HTTP-Reservierungen: genau 2 im Testkontingent — bestanden
- Abbruch beseitigt Testdaten und gibt Quota frei — bestanden
- Ganzdatei-Hash verhindert Freigabe trotz gültiger Teil-Hashes — bestanden
- Beschädigter Provider-Teil wird beim Abgleich erkannt — bestanden
- Andere Quota-Policy bei Reopen verweigert — bestanden

### Browser-Kern in Node
- Testbytes: 3 unterschiedliche Teile à 8 KiB — bestanden
- Fehlende Bestätigung bei gespeichertem Teil — bestanden
- Serialisierter Neustart und Bestandsabgleich — bestanden
- Retry schreibt keinen doppelten Teil — bestanden
- Verfälschtes Byte blockiert Abgleich — bestanden
- Testabbruch löscht Testteile — bestanden
- Abschluss sperrt Änderungen — bestanden

### V0.7-Modellregression
- 40 MB → Supabase — bestanden
- 120 MB → B2 — bestanden
- 50 MB Dateigrenze — bestanden
- Ungültige Eingaben — bestanden
- Supa voll: B2-Fallback — bestanden
- B2 Limit: 5+5 GB verweigert, 5+4 akzeptiert — bestanden
- Pause blockiert Teil, Resume nach serialisiertem Zustand — bestanden
- Abschluss behält Belegung und ist final — bestanden
- Abbruch gibt Reservierung frei und ist final — bestanden
- Journalgrenze 100 Aufträge — bestanden
- Unbekannter Auftrag/Aktion verweigert — bestanden

---

# Hybrid Storage V0.7 – Storage Allocation & Upload Engine · 16.12.2026

- Grundlage: tatsächlicher V0.6-Editor und Masterliste. Ein isoliertes Testlabor ergänzt den Editor; Entfernen des neuen Scriptblocks ergibt exakt die V0.6-Datei. 102 bestehende Scriptblöcke (inkl. eines leeren) unverändert; 102 nichtleere Scriptblöcke syntaktisch geprüft. Exportengine unverändert, aber kein neuer Exporttest.
- Lokale Simulation: automatische Speicherwahl, 900 MB Supabase-Testbudget, 50 MB Dateigrenze, 9 GB B2-Testbudget, atomar geplante IndexedDB-Reservierungen, Auftragsjournal, simulierte 10-MB-Schritte, Pause/Fortsetzung, Abbruch, Abschluss. Keine echten Mediendaten oder Provider-Aufrufe; keine Kostenfreigabe. Die Zahlen sind Testbudgets, nicht Live-Kontingente.
- 11/11 tatsächlich ausgeführte Node-Modelltests der originalen Laborfunktionen bestanden, inkl. Fallback, Grenzen und Wiederaufnahme aus serialisiertem Zustand. Keine echte Byteübertragung. Chromium-Navigation wurde durch die Umgebung mit ERR_BLOCKED_BY_ADMINISTRATOR verweigert (HTTP, synthetische URL und file://); daher IndexedDB-Persistenz, parallele Browser-Tabs und vollständiger Editor-Smoke nicht bestätigt. Kein isolierter PostgreSQL-Server verfügbar. Kein neuer Live-B2-Nachweis, keine produktiven Änderungen.
- Weiter offen: tatsächliche PostgreSQL-Parallelität, kontoweite Provider-Nutzung, reale Upload-/Download-/Resume-Pfade, vollständige Editor-/Cloud-/Exportregression. Zusätzlicher produktiv freigegebener Speicher weiterhin 0 Byte.
- Masterliste unverändert 21 erledigt, 55 teilweise, 2 offen; 57 verbleibend, 14 Erweiterungsvorschläge. 0 neu abgeschlossen, 0 wiedereröffnet. V0.6-Historie vollständig byteidentisch angehängt.

---

# Hybrid Storage V0.6 – Bucket Inventory & Client Validation (16.12.2026)

- Grundlage: tatsächlicher Editor Hybrid 0.5.1, Masterliste 0.5. Kostenschutz vom Nutzer freigegeben unter Voraussetzung fehlender Zahlungsmethode und Einhaltung der kostenlosen Limits; kein eigener Nachweis der Kontokonfiguration. Kein kostenpflichtiger Tarif, keine zusätzliche Kostenfreigabe.
- Live lesend: Projekt ACTIVE_HEALTHY, PostgreSQL 17.12, pf-media privat, 0 Objekte und 0 Byte im abgefragten Bucket, 50.000.000 Byte pro Datei. Diagnose V6 und bereits vorhandene Inventarfunktion pf-b2-inventory-v06 V1 ACTIVE, JWT aktiv. Quellcode der Inventarfunktion rückgelesen: private Bucket-Prüfung, Dateiversionen, unfertige Multipart-Uploads und Teile, paginiert, maximal 24 Inventar-Aufrufe; accountUsageVerified=false, allocatableBytes=0, mediaEnabled=false. Kein neuer Aufruf an B2, kein produktiver Schreibvorgang in dieser Runde.
- Editor: Schritt 3 „B2-Bestand prüfen“ integriert; bestehende Anmeldung, manuelle Abfrage, Sitzungsschutz, 60s clientseitige Wiederholsperre, strikt gefilterte JSON-Ausgabe, Plausibilitätsprüfung und konsequent gesperrter Medienpfad. Nur isolierter Diagnoseabschnitt geändert. 101/101 Inline-Syntaxprüfungen, 100 andere Inline-Blöcke exakt, Wiederherstellung ursprünglicher Diagnose ergibt byteidentische V0.5.1. Exportengine unverändert gegenüber dieser Basis; kein echter Exporttest.
- Tatsächlich in Chromium (390 px, isolierter Diagnose-Abschnitt mit künstlichen Serverantworten) 13/13 Prüfungen bestanden. Kein realer Smartphone-, Live-B2-, vollständiger Editor-, Cloud- oder Export-End-to-End-Test. Erstlauf mit fehlerhaftem Testharness korrigiert (Dokument zwischen Tests neu geladen).
- Weiter offen: echte V6-/Inventar-Antwort mit bestehender Admin-Sitzung, kontoweite Nutzung inkl. weiterer Buckets, serverseitig verbindlicher Download-/Transaktionsschutz, echte isolierte PostgreSQL-Parallelprüfung (lokaler Server fehlt), realer Upload-/Download-/Resume-Pfad und vollständige Regression. 9 GB B2 Ziel, zusätzlich tatsächlich freigegeben: 0 Byte. Keine produktive Änderung.
- 78 Master-Aufgaben: 21 erledigt, 55 teilweise, 2 offen; 57 verbleibend, 14 Erweiterungsvorschläge. Keine Hochstufung; 0 neu abgeschlossen, 0 wiedereröffnet. V0.5-Historie folgt byteidentisch.

---

# Hybrid Storage V0.5 – Security Gate & Reconciliation Lab (16.12.2026)

- 78 Master-Aufgaben: 21 erledigt, 55 teilweise, 2 offen; 57 verbleibend, 14 Erweiterungsvorschläge. 0 neu abgeschlossen, 0 wiedereröffnet. Kein Status künstlich hochgestuft.
- Live lesend: Supabase ACTIVE_HEALTHY, PostgreSQL 17.12, pf-media privat, 0 Objekte, 50.000.000 Byte Dateigrenze, kein pf_hybrid_private Schema. Diagnose V6 aktiv, JWT aktiv, Quellcode rückgelesen. V6 nicht neu aufgerufen; privateBucketVerified und Kontocaps offen.
- Neu: lokales Security-Gate-/Reconciliation-Modell (15/15 neue Tests); 15/15 bestehende Ledger-Tests erneut bestanden. HTTP: 24 konkurrierende Anfragen, 10 akzeptiert, 14 korrekt abgewiesen. Keine Provider-I/O, keine produktiven Änderungen. Medienfreigabe gesperrt.
- Tatsächlicher V22.73-Quellvergleich: 98/99 Basisskripte exakt, eines exakt nach Entfernung des isolierten Diagnosezusatzes, alle 124 Basisstile exakt. 101/101 Inline-Syntaxprüfungen. Editorbytes vollständig unverändert, auch Exportengine. Titel bleibt V22.71; keine echte Exportregression behauptet.
- Entwicklungscenter V0.5: Browserprüfung bei 390px bestanden (Nachweis-Gate bleibt gesperrt, Filter, Weiter-Button, kein horizontaler Überlauf, keine Page Errors). Kein echter Mobilgerätetest. PostgreSQL-Parallelprüfung, kontoweite Provider-Reconciliation, B2-Medienpfad und vollständige Editor-/Cloud-/Exportregression offen.
- V0.4-Historie folgt byteidentisch.

---

# Hybrid Storage V0.4 – Security Gate (16.12.2026)

- Nutzer-Praxistest 18:30: HTTP 200, ok/authorized/bucketScoped/endpointMatch/canRead/canWrite/canList true. Private Bucket und Caps nicht bestätigt. Kein Medienverkehr.
- Diagnosefunktion pf-b2-diagnose-v03 V6 ACTIVE, JWT aktiv, Rückleseprüfung bestätigt neuen lesenden Bucket-Test und gesperrte Medienfreigabe. Live-Aufruf V6 offen.
- Backblaze-Kontocaps und kontoweite Speichernutzung müssen bestätigt werden. Keine B2-Medienuploads oder Downloads ausgeführt. PostgreSQL-Integration und vollständige Regression weiterhin offen.
- Editor und Exportengine unverändert. Keine Änderung der Master-Zählung: 21 abgeschlossen, 55 teilweise, 2 offen; 14 Erweiterungsvorschläge. Keine Hochstufung. Historie folgt byteidentisch.

---

# Hybrid Storage V0.3 — Connection-Nachtrag (16.12.2026)

- Supabase-Projekt ACTIVE_HEALTHY, Organisation Free live bestätigt. Separate Edge Function `pf-b2-diagnose-v03` V1 ACTIVE, JWT-Verifikation aktiv. Quellcode über Management-API zurückgelesen; keine Upload-Operation.
- Autorisierte Diagnose mit tatsächlichen Secret-Namen B2_KEY_ID, B2_APPLICATION_KEY, B2_BUCKET, B2_ENDPOINT. Keine Secret-Werte ausgegeben. Admin muss `config` und danach `authorize` über POST ausführen; kein Aufruf ausgeführt, keine B2-Antwort bestätigt.
- Kein Medienverkehr, keine Änderung an bestehenden Funktionen, Tabellen oder Medien. B2-Medienfreigabe bleibt gesperrt; Kontocaps, PostgreSQL-Paralleltest und vollständige Editor-Regression bleiben offen. Historische lokale Tests nicht als neue Live-Tests gezählt.
- 78 Master-Aufgaben (21 vollständig, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge. Keine Hochstufung. Originalhistorie folgt byteidentisch.

---

# Hybrid Storage V0.3 · 16.12.2026

78 Master-Aufgaben (21 erledigt im bisherigen Prüfumfang, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 57 verbleibend. Neu abgeschlossen: 0; wiedereröffnet: 0; keine Hochstufung. Historie V22.73 vollständig byteidentisch angehängt. Editor-Basis: tatsächliche Hybrid 0.2 Clean, Titel V22.71; keine Zusammenführung mit V22.73 behauptet.

- Live-Supabase lesend: privater pf-media-Bucket, 50.000.000 Byte pro Datei; 0 Objekte bei Abfrage, keine unbekannten Objektgrößen; keine B2 Edge Function vorhanden.
- B2: Kostenlimits/Secrets nicht live einsehbar, keine B2-Anfrage, keine Freigabe.
- Lokaler Server: persistente SQLite-Transaktionen, tatsächliche parallele DB-Verbindungen und HTTP-Requests, Wiederaufnahme im neuen Prozess, Referenzintegrität, Downloadbudget und FFmpeg-Dekodierung eines Testvideos geprüft. PostgreSQL-Entwurf nicht ausgeführt.
- V0.2-Logik: 20/20 erneut bestanden (Modell). Kein vollständiger Browser-/Cloud-/Exporttest. Keine produktiven Änderungen.
- Entwicklungscenter getrennt von Editor-App.

---

# Phoenix Flames · Master-Checkliste V22.73

# Phoenix Flames V22.73 · Persistent Upload & Timeline Navigation
16.12.2026 · Grundlage: tatsächliche V22.72, Quellstruktur und Masterliste

## Entwicklungsstand
Lokale Testversion, keine Produktionsfreigabe. 78 Aufgaben (21 erledigt im bisherigen Prüfumfang, 55 teilweise, 2 offen), 57 verbleibend. Keine neuen IDs, keine neu abgeschlossenen oder wiedereröffneten Aufgaben. Neun ausgewählte Teilpunkte bearbeitet/untersucht. Alle historischen Einträge und 14 Erweiterungsvorschläge bleiben erhalten.

| Auswahl | Umsetzung und Grenze |
|---|---|
| Kostenloser Zusatzspeicher | Backblaze B2 untersucht: 10 GB freier Speicher, Anmeldung ohne Kreditkarte möglich; Freikontingente für Datentransfer, nicht alle Transaktionen durch Caps begrenzbar. Kein Konto, Anbieter oder Zugang aktiviert. 0 GB zusätzlich verbunden. |
| Persistente Upload-Warteschlange | Auftragsjournal in localStorage mit Dateiname, Größe, Änderungszeit, Status, bekannter Inhaltskennung und Event-/Qualitätswahl. Kontogebunden; keine Originaldateien oder Zugangsdaten im Journal. Maximal 100 Dateien. |
| Wiederaufnahme nach Browser-Neustart | Gespeicherten Auftrag laden, ausstehende Originale erneut wählen, eindeutige Metadatenzuordnung, bekannte Hashes vor Upload vergleichen, fertige Dateien überspringen, vorhandene Videoteile über bestehende Serverprüfung abgleichen. Keine Byte-genaue Fortsetzung, keine automatische Dateifreigabe; gleicher Browser/Origin nötig. VM-Simulation statt echter Neustartabnahme. |
| Speicher- und Referenzdiagnose | Serverbelegung, Reservierungen, sichtbare Dateisumme, Differenz und Rest bis 900 MB; bekannte Gruppengröße und erwartete Teile. Differenz ist kein Löschbeleg; keine vollständige Prüfung fremder Browser. |
| Zeitmarken-Navigation | Sortierte auswählbare Markierungen, vorige/nächste Marke, Sprung mit Timeline-Zentrierung. Grenzfälle der tatsächlichen Hilfsfunktionen VM-geprüft. |
| Clipgriffe und Verschieben | Vorhandene V22.72-Bedienelemente erhalten. Browser-Praxistest vorbereitet, aber durch Laufzeitumgebung blockiert. Keine praktische Abnahme. |
| Timeline-Zoom und Scroll | Zoom um Abspielkopf, seitenweises Scrollen. Kein neuer Schnittalgorithmus. Browserprüfung offen. |
| Mobiles Querformat und Touch | Zusätzliche Größenregeln für Navigationsleiste und Auftragsjournal. Kein echtes Mobilgerät getestet. |
| Event-Gruppierung und Kacheln | Eventüberschriften mit Anzahl der passenden Videos. Vorhandene Kachel-/Listenansicht erhalten; interaktive Browserprüfung offen. |

## Tatsächlich ausgeführte Prüfungen
- 98 Inline-Skripte per Node VM kompiliert, 124 Stilblöcke und 328 statische HTML-IDs strukturell geprüft. Zusammenbau bytegleich (SHA-256 35e4526fc1b445e1477384c51e4f530e490f18f15cc28df41f8a360ad4a82269).
- 52 bestehende Regressionseinzeltests bestanden, darunter MP4-Mux-Test mit Testdatei; ffprobe erkennt H.264 (320 × 240) und AAC. Kein neuer 4K-Originalvergleich.
- 12 simulierte Exportabläufe bestanden.
- 12 neue VM-Testfälle bestanden: 10 Auftragsjournal-/Wiederaufnahmefälle (einschließlich Kontotrennung, fehlender/mehrdeutiger/falscher Datei, übersprungener fertiger Dateien, lokaler Löschung und beschädigter Daten), 2 Zeitmarkenfälle (Sortierung und Grenzen). Upload und Browser-Speicher in VM simuliert.
- 4 bestehende Verweis-VM-Tests erneut bestanden: lokale Referenzen, lesender RPC, Eigentümerschutz, fehlender Eintrag.
- Vollständige Browserprüfung: HTTPS-Testnavigation durch ERR_BLOCKED_BY_ADMINISTRATOR blockiert; set_content-Versuch mit Timeout. Kein erfolgreich abgeschlossener UI-Test, insbesondere keine Aussage über Drag, Touch, Kacheln oder echte Wiederaufnahme über Neustart. Browser-Testskripte und Fehlerlogs liegen bei.
- Vier bestehende Skripte geändert (018-cloud-feedback, 024-timeline-media, 091-pf2256-cloud-ui-js, 095-version); übrige 94 Skripte byteidentisch. Exportkern und vorhandene Exportprüfungen nicht geändert. Neue CSS-Datei 123-pf73.css.
- Keine Website-Veröffentlichung, keine produktiven DB-/Storage-Schreibvorgänge und kein kostenpflichtiger Anbieter aktiviert.

## Konkreter Praxistest
1. Editor V22.73 in Chrome/Edge öffnen → Team Cloud → anmelden → Speicher & Upload → Smart Cloud · 22.73. Zwei kleine Testvideos auswählen. Upload starten (erzeugt echte Vorschauen im bestehenden Teamkonto), dann unterbrechen. Browser schließen und dieselbe HTML-Datei im selben Browser wieder öffnen.
2. Wieder anmelden → Smart Cloud → Gespeicherten Auftrag laden. Erwartet: Dateinamen und Status; Fortsetzen gesperrt, solange Originale fehlen. Unter Originaldateien erneut auswählen die ausstehenden Dateien wählen. Warteschlange fortsetzen. Erwartet: fertige Einträge bleiben fertig; bekannte Videoteile werden abgeglichen. Nicht mit wichtigen Originalen testen. Bei leerem Journal kann der Browser localStorage für lokale Dateien blockieren.
3. Smart Cloud → Speicherübersicht aktualisieren: Serverbelegung, reserviert, sichtbare Liste, Differenz und Restbudget erwarten. Keine Löschung auslösen.
4. Schnittstudio → zwei kurze Hauptspurclips einfügen → zwei Zeitmarken an unterschiedlichen Abspielpositionen setzen. Menü Zeitmarke wählen / ‹ Marke / Marke › ausprobieren. + Kopf und − Kopf sowie ‹ Seite / Seite › prüfen. Abspielposition darf beim reinen Scrollen nicht wechseln.
5. Hauptclip auswählen → Clip nach rechts/links verschieben → Undo; dann einen vorher verkürzten Clip am rechten Griff verlängern bzw. Ende + drücken. Quellende nicht überschreiten. Dieselben Schritte am Handy im Querformat prüfen.
6. Team Cloud → Nach Event gruppieren → Anzahl und Karten mit Event und ohne Event prüfen; Listenansicht und Rasteransicht wechseln.

## Quellen Zusatzspeicher
https://www.backblaze.com/cloud-storage/pricing?pubDate=20261208
https://www.backblaze.com/sign-up/cloud-storage
https://www.backblaze.com/docs/cloud-storage-data-caps-and-alerts
https://www.backblaze.com/docs/en/cloud-storage-create-and-manage-caps-and-alerts
Kein verifizierter harter Null-Euro-Deckel für sämtliche Abrechnungsarten im eigenen Konto; vor Integration separat prüfen. Zugangsschlüssel niemals im HTML hinterlegen.


---

## Vollständiger vorheriger Stand V22.72 und Archiv

# Phoenix Flames · Master-Checkliste V22.72

# Phoenix Flames V22.72 · Storage & Advanced Timeline
16.12.2026 · Grundlage: tatsächliche V22.71 (HTML, Quellpaket und Masterliste)

## Ergebnis
Teilimplementierung zur lokalen Erprobung. Keine Produktionsfreigabe. 78 Aufgaben (21 erledigt im bisherigen Prüfumfang, 55 teilweise, 2 offen), 57 verbleibend. Keine Neubewertung, keine neuen IDs, keine wiedereröffneten oder neu abgeschlossenen Aufgaben. Die 12 ausgewählten Teilfunktionen werden separat dokumentiert; sie überschneiden sich mit vorhandenen Aufgaben. Alle historischen Einträge einschließlich 14 Erweiterungsvorschlägen bleiben erhalten.

| Auswahl | Stand / Grenze |
|---|---|
| Kostenloser Zusatzspeicher | Geprüft; nicht aktiviert. Firebase Storage verlangt seit 03.02.2026 Blaze; R2 hat 10 GB-Monate Freikontingent und kostenpflichtigen Mehrverbrauch. Kein abgesicherter zusätzlicher 0-Euro-Cloudspeicher verbunden. Hinweis im Smart-Cloud-Dialog. |
| Dateiverweise | Neuer Verweise-Button an Medienkarten. Lokale Medien, Hauptclips, Zusatzspuren, bekannte Teile und konservativer Verweisschutz. Kein vollständiger Scan fremder Browser/Kopien. |
| Löschvorschau | Nur eigene Papierkorb-Einträge: bestehende RPC ausschließlich mit step=check, confirm_id=null. Zeigt Cloud-Verweise, Kommentare, Zustand und Dateigröße; keine Löschung. Die tatsächliche Löschsperre V22.71 bleibt unverändert. |
| Upload-Wiederaufnahme | Fortsetzen-Button, fertige Dateien derselben Sitzung überspringen, vorhandene Videoteile durch bisherige Inhaltsprüfung abgleichen. Keine Byte-Wiederaufnahme, keine persistente Dateiwarteschlange nach Browserneustart. |
| Papierkorbfilter | Namens-/Projekt-/ID-Suche und Filter eigene Einträge. Keine serverseitige neue Abfrage. |
| Wiederherstellung | Zusätzliche explizite Rückholbestätigung vor bestehender Wiederherstellung, bestehende Eigentümer-/Serverprüfung erhalten. Kein Massen-Restore, keine Wiederherstellung gelöschter Daten. |
| Zeitmarken | Direkter Button in der Timeline setzt die vorhandene Projektmarkierung am Abspielkopf und erneuert die Timeline. |
| Sichtbarer Verschiebe-Button | Vor-/Zurück-Schaltflächen für ausgewählten Hauptspurclip, bestehender moveClip/Undo-Pfad. Keine neue Zusatzspur-Logik. |
| Rechtes Clipende herausziehen | Bestehender Drag-Griff hervorgehoben und verbreitert, zusätzlicher Ende+-Button nutzt den vorhandenen Feinschnitt-Schritt und die Quellgrenze. Keine neue Drag-Engine. |
| Karten gruppieren | Umschaltbare Event-Gruppierung in Team Cloud über vorhandene Metadaten; ohne Event als Fallback. |
| Mobile Querformatansicht | CSS für kompaktere Leisten, Dialoggröße und Cloud-Kachelraster. Geräteprüfung offen. |
| Upload-Warteschlange | Reihenfolge, Status pro Datei, Fehlerstopp und Fortsetzung im gleichen Tab. Event-/Qualitätswechsel erfordert Neuauswahl. Keine parallelen Uploads. |

## Prüfungen dieser Ausgabe
- 98 Inline-Skripte, 123 CSS-Blöcke und 327 statische HTML-IDs: Struktur- und JavaScript-Syntaxprüfung bestanden; Zusammenbau SHA-256-bytegleich.
- 52 vorhandene Regressionseinzeltests inklusive realem MP4-Mux-Test; 12 simulierte Exportabläufe und drei Formatprüfungen erneut bestanden. Kein neuer Exportqualitätsvergleich mit Originalkameramaterial.
- 6 neue VM-Tests der tatsächlichen Warteschlangenfunktionen mit simuliertem Upload/Cloud: Auswahl, Fehlerstopp, Konfigurationsschutz, Wiederaufnahme ohne bereits fertige Dateien, erneuter Start ohne doppelte Arbeit, leere Auswahl.
- 4 neue VM-Tests der tatsächlichen Verweisfunktion: lokale Verweise ohne RPC, nur lesende RPC-Argumente, Eigentümerprüfung und fehlender Eintrag. Keine neue Live-Datenbankprüfung.
- Chromium 144: ein Zwischenstand startete mit simulierten Storage-/Crypto-APIs ohne Seitenfehler und öffnete den Smart-Cloud-Dialog. Normale Datei- und localhost-Navigation wurden von der Laufzeitumgebung blockiert; weiterer simulierter Browser-Durchlauf brach durch Timeout ab. Vollständige Browser-, Geräte-, Drag-, Gruppierungs-, Filter- und Restore-Interaktion für die Endfassung nicht abgenommen.
- Vier bestehende Skripte wurden geändert (018-cloud-feedback, 024-timeline-media, 091-pf2256-cloud-ui-js, 095-version); die anderen 94 Skripte sind byteidentisch. Exportimplementierungen und vorhandene Exportprüfungen nicht geändert; der übrige Cloud-/Timeline-Code in den geänderten Skripten ist gezielt erweitert. Neue CSS-Datei 122-pf72.css.
- Keine Website-Veröffentlichung, keine produktiven DB- oder Storage-Schreibvorgänge, keine neuen kostenpflichtigen Dienste aktiviert.

## Praxistest (mit bestehenden eigenen Testdateien)
1. HTML in Chrome/Edge öffnen → Team Cloud → anmelden → Speicher & Upload → Smart Cloud · 22.72. Zwei kurze Videos auswählen. Die Warteschlange zeigt zwei Einträge. Upload starten (erzeugt echte Vorschauen im Teamkonto); unterbrechen und im gleichen Tab „Warteschlange fortsetzen“ wählen. Fertige Dateien bleiben fertig, vorhandene Teile werden vom alten Abgleich übersprungen. Browser nicht schließen, solange Dateien ausgewählt bleiben sollen.
2. Team Cloud → Medienkarte → Verweise. Lokale Hauptclips/Zusatzspuren und bekannte Teile erwarten. „Cloud-Verweise: nicht geprüft“ bei aktiven Karten ist beabsichtigt.
3. Team Cloud → Papierkorb öffnen → Suchfeld und Meine Einträge testen. Bei eigenem Testeintrag Löschvorschau öffnen; anschließend schließen. Nichts endgültig löschen. Wiederherstellen wählen und den Dialog zunächst abbrechen. Nur bei gewünschter Wiederherstellung erneut bestätigen.
4. Team Cloud → Nach Event gruppieren. Eventüberschriften und unveränderte Karten prüfen; erneut drücken, um Gruppierung auszuschalten.
5. Schnittstudio → zwei kurze Hauptspurclips einfügen → ersten oder zweiten Clip auswählen → ← Clip / Clip →. Reihenfolge prüfen; rückgängig machen. Abspielkopf setzen → ◆ Zeitmarke; Markierung auf Timeline erwarten. Einen Clip vorher einkürzen, danach rechten orangefarbenen Griff nach rechts ziehen oder Ende + drücken. Quellende darf nicht überschritten werden. Dieselben Schritte am Handy im Querformat prüfen.

## Nächste Abnahme
Reale Tests mit Dennis/Aphi/Lena; keine weiteren Löschtests ohne ausdrückliche Freigabe. Externen Speicher nur nach Nachweis einer harten, abrechnungssicheren 0-Euro-Grenze; alternative lokale Originale beibehalten. Weitere vorgeschlagene Funktionen: Originale für Zusatzspuren, Sammelverknüpfung, Schnittvergleich, Teamkommentar-Wiederherstellung.

Quellen zur Tarifprüfung (16.12.2026): https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024 und https://developers.cloudflare.com/r2/pricing/.


---

## Vollständiger bisheriger Stand V22.71 (unverändert)

# Phoenix Flames · Master-Checkliste V22.71
78 bisherige Aufgaben · 21 erledigt · 55 teilweise · 2 offen. Kein neuer Abschluss der bisherigen Liste ohne Live-Abnahme. Die folgende Auswahl enthält 15 bearbeitete Punkte, darunter die begrenzte Team-Transfermessung. Sie überschneiden sich mit bisherigen Zielen und werden separat geführt.
# Phoenix Flames V22.71 · Team Cloud und Papierkorb
16. Dezember 2026 · Basis V22.70

## Funktionen und Grenzen

1. Team Cloud → Papierkorb öffnen → Endgültig löschen … erscheint für eigene Quellen im eigenen Papierkorb. Erst der Bestätigungsdialog startet die Entfernung. Der Vorgang entfernt auch zugehörige Kommentare, Freigaben, Titelbild und Vorschläge. Eine lokale Originaldatei bleibt unverändert.
2. Prüfung der aktuellen Medienbibliothek, der Wiederherstellungsdaten und drei automatischer Sicherungen in diesem Browser sowie der gespeicherten Cloud-Revisionen über Video-ID oder Inhaltskennung. Externe Projektkopien, andere Browser und ältere Quellen ohne erkennbare Kennung können unentdeckt bleiben. Ohne sicheren Prüfstatus kann der Editor abbrechen.
3. Der Editor fragt vor und nach erfolgreichem Löschen die gesamte Belegung ab. Die Differenz kann parallele Änderungen enthalten.
4. Bei einer Smart-Cloud-Aufnahme werden die bekannten Teile desselben Inhalts auf Verweise geprüft. Nur der bestätigte Teil wird entfernt. Eine Lücke bleibt auf der Zeitachse erkennbar, wenn der Abruf fehlschlägt.
5. Smart Cloud → Teamauswahl → Zur Aufräumliste. Jedes Mitglied kann einen Vorschlag setzen und seine eigene Stimme zurückziehen. Vorschläge lösen keine Löschung aus. Neu öffnen oder Speicher aktualisieren lädt den Teamstand.
6. Hauptspur nachträglich verknüpfen. Das Original wird lokal anhand seines Inhalts geprüft. Schnittgrenzen und quellbezogene Marker erhalten den Zeitversatz des Teils. Bei Verwendung derselben Quelle in Zusatzspuren wird der Austausch blockiert. Vor dem Austausch Projekt sichern.
7. Videoimport bis vier Stunden, regulärer Dateiimport bis 32 GiB. Separate Grenzen für Audio, Zusatzspuren, Cache und Export bleiben bestehen. Die Grenzwerte sind keine Leistungszusage für 4K.
8. Gemeinsame Zeitleiste im Smart-Cloud-Dialog. Sie lädt den benötigten Teil. Einzelne Medienkarten bleiben erhalten. Zwischen den Teilen kann eine Ladepause entstehen.
9. Exportwarnung bei fehlenden Quellen und erkannten Vorschauen. Der Nutzer kann die verfügbare Qualität bestätigen. Ein fehlendes Medium kann den Export trotzdem verhindern.
10. Vergleich mit zwei Playern. Die Vorschau führt, das Original folgt stumm. Keine Garantie für Bildgenauigkeit.
11. Datensparmodus verhindert Hover-Start bei erkanntem Mobilfunk und bei aktiviertem Sparmodus. Ist die Verbindungsart unbekannt, ist der Modus anfangs eingeschaltet.
12. Nach Teil pausieren hält vor der nächsten Teilberechnung. Nach dem letzten Teil ist kein weiterer Halt nötig.
13. Freie Minuten aus Restbudget bis 900 MB für 480p kompakt, 720p Standard und 720p Bewegung. Einschließlich geplanter Tonrate und 6 Prozent Reserve. Schätzung.
14. Der Server summiert gemeldete Dateigrößen erfolgreicher Downloads in Studio-Import und Vergleich nach UTC-Monat. Kein vollständiger Supabase-Verbrauch. Streaming, externe Links, Uploads, Datenbankverkehr, ältere Versionen und fehlgeschlagene Messmeldungen fehlen. Werte sind clientgemeldet.
15. Projekt & Kommentare sichern lädt eine JSON-Datei mit Schnittdaten und Kommentaren zu erkannten Cloud-Quellen und dem ausgewählten Clip. Ohne Videodateien. Das normale Laden der Schnittdaten stellt die Kommentare nicht automatisch in der Cloud wieder her.

## Praxistest ohne Löschen

1. Editor öffnen → Team Cloud → anmelden → Papierkorb öffnen. Bei einer eigenen Quelle „Endgültig löschen …“ wählen. Es muss eine Schutzmeldung oder die Bestätigung mit Dateiname, Teilezahl und Kommentarzahl erscheinen. Bei der Bestätigung „Abbrechen“ wählen. Der Eintrag bleibt erhalten. Bei leerem Papierkorb entfällt dieser Test.
2. Team Cloud → Smart-Cloud-Teil auswählen → Smart Cloud · 22.71 → Lokales Original verbinden → Vergleich laden. Die beiden Player sollen denselben Moment zeigen. Den Regler über eine Teilgrenze ziehen und die Originalzeit prüfen.
3. In einem Testprojekt einen Vorschauclip schneiden. Smart Cloud → Projekt & Kommentare sichern → passendes Original auswählen → Original im Schnitt ersetzen. Prüfen, ob Startbild und Schnittlänge erhalten bleiben.
4. Smart Cloud → Teamauswahl → Zur Aufräumliste. Mit einem zweiten Konto die Ansicht aktualisieren. Eine Stimme erwarten. Anschließend beim ersten Konto zurückziehen.
5. Nur für eine beabsichtigte endgültige Entfernung bestätigen. Falls die Verbindung danach abbricht, Papierkorb aktualisieren und die Entfernung für genau diesen Eintrag erneut abschließen. Während der vorgemerkten Entfernung ist Wiederherstellen gesperrt.

## Prüfstand

- Chromium 131 mit Playwright. Cloud-Anmeldung, Dateispeicher und Netzwerkfehler simuliert. Echte Videowiedergabe, Proxy-Erstellung, Pause und Fortsetzung, Teilwechsel beim Vergleich, Austausch mit Zeitversatz von 0,250 auf 2,254 s, falsches Original, Speichergrenze, Löschabbruch und bestätigte Reihenfolge, Archivdownload mit Testkommentar. Die Quellprüfung las 1.860 Sekunden aus einem synthetischen Testvideo mit 64 × 64 Pixeln. Kein 4K-Dauertest.
- Isoliertes PostgreSQL mit PGlite und nachgebildeten Tabellen. Fremdes Eigentum, fehlende Bestätigung, Verweis auf Geschwisterteil, nachträglicher Verweis während der Löschung, blockiertes Wiederherstellen, Abschluss erst nach Entfernung, Schutz des zweiten Teils und Transferzähler geprüft. Kein produktiver Storage-Löschtest.
- Im bestehenden Supabase-Projekt wurde die Migration pf71_protected_trash_and_team_metrics eingerichtet. Rechteprüfung der öffentlichen Löschfunktion für anonyme Nutzer negativ und für authentifizierte Nutzer positiv. 7 Videoeinträge, 0 laufende Entfernungen nach Einrichtung. Keine bestehenden Videos gelöscht. SQL im Paket ist bereits angewendet.
- 98 Inline-Skripte statisch geprüft, Wiederaufbau bytegleich, 52 Einzeltests, 12 simulierte Exportabläufe und drei Formatprüfungen bestanden.
- Ausstehend sind ein echter Mehrbenutzertest, der Abgleich der Speicherfreigabe nach einer gewollten realen Löschung und Belastungstests mit Kameradateien. Keine Website-Veröffentlichung.

## Verlauf bis V22.70
# Phoenix Flames · Master-Checkliste V22.70
Die bisherige Liste mit 78 Aufgaben bleibt unverändert. 21 erledigt, 55 teilweise, 2 offen. Die 15 gewählten Cloud-Funktionen werden separat geführt, da sie sich mit früheren Aufgaben überschneiden. Alle 15 sind im Code berücksichtigt. Die Live-Abnahme steht aus.
# Phoenix Flames V22.70 · Smart Cloud
16. Dezember 2026 · Basis V22.69

## Erster Praxistest
1. Die HTML-Datei in Chrome oder Edge öffnen. Team Cloud → anmelden → Speicher & Upload → Smart Cloud · 720p. Die Belegung sollte aus Supabase geladen werden. Die bisherige Schaltfläche „Videos hochladen“ überträgt weiterhin die gewählte Datei unverändert.
2. Unter Event „Probe“ eintragen. Ein kurzes Video mit Ton wählen und „Vorschau erstellen & hochladen“ drücken. Den Tab im Vordergrund lassen. Die Verarbeitung dauert etwa die Videolänge. Erwartet werden eine neue WebM-Vorschau und ein Eintrag unter dem Event. Dieser Schritt speichert wirklich ein Video im Teamkonto.
3. Dieselbe Datei erneut starten. „Bereits vorhanden“ erwarten. Ein anderer Eventname hebt die Dublettenprüfung nicht auf. Bei einem Abbruch nach einem vollständigen Teil dieselbe Datei erneut wählen. Der laufende Teil wird neu erstellt.
4. Team Cloud → Clip → Review. Wiedergabe starten und bei 00:02 einen Kommentar setzen. Bei längeren Videos wechselt der Player am Teilende zum nächsten vorhandenen Teil, sofern die Review geöffnet bleibt. Die Position im jeweiligen Teil beginnt bei null.
5. Team Cloud → Teil auswählen → Smart Cloud · 720p → Lokales Original vor „Schneiden“ verbinden. Nach der Bestätigung schließen und „Schneiden“ wählen. Im Studio Quellauflösung, Ausschnitt und Kommentar kontrollieren. Für Teil 2 ab 120 s sollte ein Kommentar bei 2 s zur Quellzeit 122 s gehören. Erst dann exportieren. Der Export verwendet die eingestellte Ausgabeauflösung.
6. Bei Bedarf Smart Cloud → 24-Stunden-Link erstellen. Nur den ausgewählten Teil an berechtigte Personen weitergeben. Jeder mit dem Link hat bis zum Ablauf Zugriff. Bereits heruntergeladene Kopien bleiben erhalten.

## 15 Funktionen und Grenzen
| Nr. | Funktion | Verhalten |
|---|---|---|
| 01 | Eventspeicher | Summe der sichtbaren Videodateien nach Event, Projektordner oder ohne Event. Gesamtbelegung aus der Serverabfrage. |
| 02 | Upload-Prüfung | Prognose vor Verarbeitung und Prüfung der tatsächlichen Größe vor jeder Übertragung. Clientgrenze 900 MB inklusive Reservierungen, Servergrenze 950 MB. |
| 03 | Proxy | WebM mit VP8 und Opus, maximal 1280 × 720 oder hochkant, bis 30 fps. Kein Hochskalieren. Echtzeitaufnahme braucht einen aktiven Tab. |
| 04 | Original | Inhaltsprüfung in 8-MiB-Blöcken. Vor dem Schnitt verbinden. Nach Neuladen erneut auswählen. Keine automatische Umstellung bereits geschnittener Vorschauen. Studio-Import bis 30 Minuten pro Original. |
| 05 | Titelbilder | Neue Smart-Cloud-Uploads erhalten kleine JPEGs. Ältere Clips ohne Bild haben Platzhalter. |
| 06 | Wiedergabe | 650 ms Hover-Verzögerung, andere Karten pausieren. |
| 07 | Dubletten | Inhaltskennung und Teilnummer, eindeutiger Datenbankindex. Nur neue Smart-Cloud-Uploads. |
| 08 | Wiederaufnahme | Bereits eingetragene Teile überspringen, keine bytegenaue Fortsetzung. Unterbrochene Reservierungen können vorübergehend Platz blockieren. |
| 09 | Privater Zugriff | Bestehender privater Bucket und Mitgliederprüfung, neue Titelbilder mit Zeilenschutz. Ein Mitglied bei der Prüfung. |
| 10 | Freigabe | Signierter Link für 86.400 Sekunden je Teil. |
| 11 | Monatsverbrauch | Geräteschätzung je Nutzer und UTC-Monat aus Dateigrößen beim Laden oder Anfordern von Links. Keine Abrechnungsdaten. Automatische Erneuerungen können mehrfach zählen, externe Abrufe fehlen. |
| 12 | Warnungen | Speicherhinweise ab 600 und 800 MB, Uploadgrenze 900 MB, Hinweis ab geschätzten 4 GB Videoabrufen. Keine garantierte Kontingentsperre für alle Geräte. |
| 13 | Aufräumen | Vorschauen älter als 30 Tage lokal für die Sitzung markieren. Keine automatische Löschung. |
| 14 | Teilung | Gleich lange Einzelteile von höchstens 180 Sekunden. Eigene Karten, kein lückenloser Gesamtclip. |
| 15 | Zeitmarken | Beim Import des verbundenen Originals wird der Teilbeginn auf die lokale Kommentarzeit addiert. |

## Nachweise
- Chromium 131 mit Playwright. Editor direkt geöffnet und Dialog geprüft. Für die Funktionsprüfung wurden nur die Cloud-Aufrufe und die Anmeldung lokal simuliert. 360 Pixel breite Ansicht ohne horizontalen Überlauf des Dialogs.
- Echtes Testvideo mit 320 × 240 Pixeln. FFmpeg dekodierte 120 Bilder und eine Opus-Spur mit Spitzenpegel −18 dB. Dauer laut Container 4,008 Sekunden.
- Dublette, Verknüpfung des passenden Originals, falsches Original, Gültigkeitsparameter des Links und Speicherstopp geprüft. Für den Ausfalltest wurde die maximale Teildauer in der Testkopie auf 2,1 Sekunden verkürzt. Nach dem Wiederanlauf lagen zwei unterschiedliche Teile vor.
- 98 Inline-Skripte statisch geprüft, Wiederaufbau bytegleich. 52 Einzelprüfungen, 12 simulierte Exportabläufe und drei Formatprüfungen bestanden.
- Supabase-Migration im Projekt phoenix-flames-editor angewendet. Spalte pf70, eindeutiger Index und Tabelle pf70_posters mit RLS angelegt. Anonyme Leserechte der neuen Tabelle ausgeschlossen. Keine Videos hochgeladen, keine Einladungen verschickt, keine Tarifänderung. Das SQL im Paket ist bereits ausgeführt.
- Offen bleiben der echte geräteübergreifende Upload, Wiedergabe und Freigabe mit einem zweiten Konto, längere 4K-Originale, Übergänge zwischen Teilen und die Genauigkeit von Zeitmarken nach dem Export. Die HTML-Datei ist nicht auf der Website veröffentlicht.

## Verlauf bis V22.69
# Phoenix Flames V22.69 · Exportprüfung
16. Dezember 2026 · Basis V22.68

78 Aufgaben · 21 erledigt · 55 teilweise · 2 offen · 57 verbleibend. Bearbeitet 5, 9, 15 und 26. Neu, neu erledigt und wiedereröffnet jeweils 0.

Vor dem Austausch des Downloads prüft der Editor MP4-Blockgrenzen sowie ftyp, moov und mdat. Bei WebM prüft er den EBML-Kopf und die Segmentkennung in den ersten 4096 Bytes. Das erkennt keine Schäden innerhalb einzelner Bilder oder Tonspuren. WebM mit ungewöhnlich langem Vorspann kann abgewiesen werden.

98 Inline-Skripte statisch geprüft. Der Zusammenbau aus dem Quellpaket ist bytegleich. 52 isolierte Prüfungen und 12 simulierte Exportabläufe bestanden, darunter eine um ein Byte gekürzte MP4 und ungültige Daten mit MP4-Kennung. Drei zusätzliche Dateiprüfungen mit WebM und vertauschten Formatangaben bestanden. Kein Browser- oder Handytest.

## Praxistest
1. Studio → Medien → kurzen Clip mit Ton importieren und auf V1 ziehen.
2. Studio → Export → Export-Einstellungen → Reel exportieren. Nach „Datei prüfen“ sollte der Download erscheinen. Gespeichertes Video öffnen und Bild und Ton am Ende prüfen.
3. Ohne Schnittänderung erneut „Reel exportieren“ wählen und während der Berechnung „Abbrechen“ drücken. Der erste Download sollte weiter funktionieren und als vorheriger Export erkennbar sein.

## Bisheriger Verlauf
# Phoenix Flames V22.68 · Export und Fehlerbehandlung

16. Dezember 2026 · Basis V22.67

| Aufgaben | Erledigt | Teilweise | Offen | Verbleibend |
| ---: | ---: | ---: | ---: | ---: |
| 78 | 21 | 55 | 2 | 57 |

Vier Aufgaben bearbeitet (5, 9, 15, 26). Neu 0, neu erledigt 0, wiedereröffnet 0. Die 14 Vorschläge bleiben separat.

- 5 · 98 Inline-Skripte syntaktisch gültig. Das Quellpaket erzeugt dieselbe HTML-Datei.
- 9 · Präzisionsexport wird nicht mehr pauschal durch eine fehlende Echtzeitaufnahme blockiert. Die benötigten Codecs bleiben geräteabhängig.
- 15 · Der bisherige Download bleibt bis zur Vorbereitung des neuen Links erhalten. Die Benennung hat ein Zeitlimit von drei Sekunden. Bei Verzögerung steht ein Standardname bereit. Die Zuordnung zur Review wird beim Übernehmen erneut geprüft.
- 26 · 52 isolierte Prüfungen und 10 Exportabläufe bestanden. H.264- und AAC-Pakete mit dem Editor zusammengefügt, alle 120 Bildprüfsummen und der vollständige dekodierte Ton stimmen mit der Referenz überein.

## Praxistest für den Browser

1. Studio → Medien → ein kurzes Video mit Ton importieren und auf V1 legen.
2. Studio → Export → Export-Einstellungen öffnen und „Reel exportieren“ wählen. Erwartet werden eine Statusmeldung und anschließend ein abspielbares Ergebnis mit Download.
3. Ohne Änderung am Schnitt einen zweiten Export starten und während der Berechnung auf „Abbrechen“ drücken. Erwartet werden der Abbruchhinweis und der weiterhin verfügbare erste Download. Bei Änderungen am Schnitt darf der Editor die bisherige Ausgabe wie bisher verwerfen.
4. Über „Im Projekt Review teilen“ die Zusammenfassung öffnen. Ohne Bestätigung soll keine Veröffentlichung erfolgen.

Der Test im Browser steht aus. Die Einträge ab V22.67 beschreiben frühere Fassungen.

---

# Phoenix Flames Editor V22.67

14. Dezember 2026 · Basis V22.66 · Entwicklungsstand ohne Funktionstests

## Aufgabenstand

| Gesamt | Erledigt im bisherigen Prüfumfang | Teilweise | Offen | Verbleibend |
| ---: | ---: | ---: | ---: | ---: |
| 78 | 21 | 55 | 2 | 57 |

| Bearbeitet | Neu | Neu erledigt | Wiedereröffnet | Separate Vorschläge |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 0 | 0 | 0 | 14 |

Alle 78 Kennungen und Bewertungen wurden aus der Aufgabenliste abgeglichen. Die Nachweise früherer Fassungen bleiben auf deren jeweiligen Prüfumfang beschränkt. Für V22.67 ist keine neue Aufgabe abgenommen. Die beiden offenen Punkte sind Mehrbenutzerbetrieb (18) und privates GitHub-Repository (24).

## Bedienung

| Ziel | Pfad | Wirkung |
| --- | --- | --- |
| Clip oder Feedback finden | Studio → Vorschau & Schnitt → Timeline → Schnittübersicht | Clips, Markierungen, zeitbezogenes Review-Feedback oder fehlende Medien suchen. Die Auswahl springt zur Stelle. |
| Schnell zu einem Werkzeug | Studio → Schnellzugriff oder Strg + K | Suchbegriff eingeben. Pfeiltasten wählen einen Treffer, Eingabe öffnet ihn. |
| Ton früher beginnen lassen | Clip auf V1 → Originalton → Ton trennen → Dauer wählen → J-Cut | Der Ton beginnt vor dem Bild, soweit das Original und die Tonspur Platz bieten. |
| Ton länger laufen lassen | Getrennter Originalton → Dauer wählen → L-Cut | Der Ton klingt über das Bildende hinaus. „Wie viel Ton ist verfügbar?“ zeigt bei Bedarf kürzere Alternativen. |
| Ungenutzte Medien einordnen | Studio → Medien → Clipspuren → Ohne Clip | Zählt Hauptspur, Überlagerungen und Zusatztonspuren. Separat geladene Musik ist ausgenommen. |
| Restzeit sehen | Angeheftete Live-Vorschau → Zeitangabe antippen | Wechselt zwischen Position und Restzeit. |
| Größe planen | Studio → Export → Projekt Review | Vergleicht die geschätzte Dateigröße der Datenraten mit 50 MB. Die tatsächliche Datei ist maßgeblich. |
| Eine Schnittfassung teilen | Fertiges Video → Im Projekt Review teilen | Die Übersicht erscheint vor der Veröffentlichung. Erst die Bestätigung löst die Veröffentlichung aus. |
| Rückmeldungen filtern | Team Review oder Projekt Review → Feedback durchsuchen | Sucht in der aktuellen Liste und den angezeigten Antworten. „Meine Beiträge“ bezieht sich auf den Autor des Ausgangsbeitrags. |
| Fassungen eingrenzen | Projekt Review → Nur im selben Schnittprojekt blättern | Die Vor- und Zurück-Schaltflächen bleiben bei den verknüpften Fassungen des gewählten Schnittprojekts innerhalb der Liste. |

Auf kleinen Bildschirmen liegen **Schnellzugriff** und **Schnittübersicht** in der waagerecht verschiebbaren Werkzeugleiste unter den Spuren. Der Bereich **Originalton** ist zunächst eingeklappt. Wenn du dort den Ton trennst, bleibt die Dauerwahl im Schnittbereich. Das Fenster „Wie viel Ton ist verfügbar?“ zeigt die Grenzen der aktuellen Spur und Quelle an. Eine vorgeschlagene kürzere Dauer wird erst nach Auswahl des Schnittbefehls angewendet.

## Änderungen an bestehenden Aufgaben

| ID | Änderung in V22.67 |
| ---: | --- |
| 5 | Alle 98 Inline-Skriptblöcke syntaktisch geprüft. Keine Laufzeitaussage. |
| 6 | Kompaktere Bedienfelder und Dialoge für schmale Ansichten. Die Bildschirmdarstellung bleibt ungeprüft. |
| 7 | Beim Wiederherstellen lokaler Medien den Projektstand als Wert vergleichen, auch wenn dieselbe Funktion den Wert liefert. |
| 8 | Schnittübersicht mit Seiten, Zeitangaben und Sprung zu einer konkreten Clip-ID. Medienfilter beziehen die Zusatzspuren ein. |
| 16 | Quelldateien getrennt und über ein Manifest geordnet. Die gemeinsame Benennungslogik und das Logo sind jeweils nur einmal hinterlegt. |
| 27 | Der Schnellzugriff wechselt vor dem Scrollen auf den passenden mobilen Studioreiter. |
| 29 | Umschalter zwischen Position und Restzeit. Wiederholte Textänderungen bei identischem Zeitwert entfallen. |
| 30 | Originalton auf schmalen Bildschirmen zunächst eingeklappt. Die Schnittübersicht lässt sich über die Werkzeugleiste öffnen. |
| 31 | Suche mit deutschen Stichworten und Tastaturbedienung. Tonspielraum und Erklärungen separat aufklappbar. |
| 32 | Schnellzugriff und Tastenkürzel zusammengeführt. Die in V22.59 abgewählte Cloud-Filterleiste bleibt ausgeblendet. Die zusätzliche Suche aus V22.66 ist entfernt. |
| 36 | Der Teilen-Dialog unterscheidet Export, Sicherung und Veröffentlichung. Dateiname, Dauer bei vorliegenden Metadaten und Dateigröße in der Ausgabe. |
| 50 | Schnellzugriff für Audio, Werkzeuge, Suche und Export. Eine Eingabe mit mehreren Treffern fokussiert zunächst den ersten Treffer. |
| 54 | Die bestätigte Fassung lässt sich direkt anzeigen. Bei unklarem Status führt die Schaltfläche zur Übersicht. |
| 55 | Beiträge und Antworten lokal durchsuchen, eigene Beiträge eingrenzen und die zugehörigen Zeitmarken mitfiltern. |
| 56 | Zeitbezogenes Review-Feedback in der Schnittübersicht des geladenen Projekts aufrufen. |
| 78 | Der zuvor doppelte Code zur Wahl von Name und Projektordner verwendet jetzt eine gemeinsame Funktion. |

## Technische Einordnung

- Die HTML-Datei umfasst 3.071.837 Byte gegenüber 3.962.857 Byte in V22.66. Die Ersparnis liegt bei 22,5 %.
- SHA-256 der ausgelieferten HTML-Datei ist `2f2982e78bea376dba3ee33b9e63b06e423eb48ff962cbd8140da0d2f526317c`.
- Statisch geprüft wurden Syntax, Zuordnung der geänderten Skriptblöcke, die rekonstruierte Review-Vorlage und der Zusammenbau der HTML-Datei aus dem Quellpaket.
- Keine Ausführung im Browser, keine Bedienungs-, Medien-, Cloud-, Export- oder Gerätetests. Keine Messung der tatsächlichen Laufzeit. Der Freigabestand bleibt unverändert.
- Offen bleiben insbesondere der mobile Reiterwechsel, die Wiedergabe beim Sprung zu einem Clip, die Tonverlängerung mit realen Dateien, der Projektwechsel beim Nachladen und die Veröffentlichung mit echten Teamkonten.

## Aufgabenregister

| ID | Stand | Aufgabe |
| ---: | --- | --- |
| 1 | Erledigt | Cloud-Abfragen bei großen Datenmengen |
| 2 | Erledigt | Projektimport und Extrembelastung |
| 3 | Erledigt | Datenbankperformance (bisheriger Audit) |
| 4 | Erledigt | Cloud-Datenintegrität und Paginierung |
| 5 | Erledigt | JavaScript-Syntax und grundlegende Logik |
| 6 | Teilweise | Responsive Benutzeroberfläche (V20.45) |
| 7 | Erledigt | Projektwiederherstellung (V20.45) |
| 8 | Teilweise | Videoimport und Timeline-Funktionen |
| 9 | Teilweise | Vollständigkeit des Präzisionsexports |
| 10 | Erledigt | Audioexport und Dekodierung |
| 11 | Erledigt | Grundlegender Datenbank-Zugriffsschutz (V20.45) |
| 12 | Teilweise | Echtzeitexport unter hoher Belastung |
| 13 | Teilweise | Geschwindigkeit des Präzisionsexports |
| 14 | Teilweise | Cloud-Speicherreservierung |
| 15 | Teilweise | Automatische Export-Versionszuordnung |
| 16 | Teilweise | Vereinheitlichung der Codearchitektur |
| 17 | Teilweise | Nativer WebCodecs- und MP4-Export |
| 18 | Offen | Mehrbenutzerbetrieb (Dennis, Aphi, Lena) |
| 19 | Teilweise | Langzeit- und Arbeitsspeichertests |
| 20 | Teilweise | Dauerhafte Browserspeicherung |
| 21 | Teilweise | Erweiterte Authentifizierungssicherheit |
| 22 | Teilweise | Geräte- und Browserkompatibilität |
| 23 | Teilweise | Entwicklungswerkzeuge vollständig installieren |
| 24 | Offen | Privates GitHub-Repository einrichten |
| 25 | Teilweise | Automatisierte Testpipeline |
| 26 | Teilweise | Automatische Qualitätskontrolle |
| 27 | Teilweise | Eigenständige mobile Bedienoberfläche |
| 28 | Erledigt | Kompakte Hauptnavigation |
| 29 | Teilweise | Live-Vorschau für Smartphones optimieren |
| 30 | Teilweise | Mobile Timeline und Touch-Steuerung |
| 31 | Teilweise | Werkzeugmenüs und ausklappbare Bedienfelder |
| 32 | Teilweise | Redundante Navigationselemente entfernen |
| 33 | Teilweise | Mobile Vollbild- und Fokusansicht |
| 34 | Teilweise | Hoch- und Querformat optimieren |
| 35 | Erledigt | Sichtbarer Speicherbutton im Schnittstudio |
| 36 | Erledigt | Projekt Review direkt aus dem Schnittstudio veröffentlichen |
| 37 | Teilweise | Automatische Verknüpfung von Schnittstand und Export |
| 38 | Teilweise | Gleichmäßige Bildabstände beim Android-MP4-Export |
| 39 | Erledigt | JSON-Optionen aus der normalen Benutzeroberfläche entfernen |
| 40 | Erledigt | Zentralen Bereich für Datensicherung und Wiederherstellung einrichten |
| 41 | Teilweise | Automatische Cloud-Sicherung der Schnittstände optimieren |
| 42 | Teilweise | Echte Projektordner in der Team Cloud (z. B. Ostern, Weihnachten, Lumagica), anklickbar mit allen zugeordneten Clips |
| 43 | Teilweise | Vorschaubilder für jeden Clip in der Medienbibliothek |
| 44 | Teilweise | Nur ein ausgewählter Clip gelb umrandet; andere neutral, auch bei Hover |
| 45 | Teilweise | Cloud-Einstellungen in den Login bzw. einen separaten Verbindungsdialog verschieben |
| 46 | Teilweise | Dezentes Namenskürzel unten rechts am Clip (gewünschte Beispiele B/A/L) |
| 47 | Teilweise | Keine wiederholten Hinweise „Cloud-Einstellungen bereits eingerichtet“ im Team Review |
| 48 | Teilweise | Projektübersicht im Team Review mit gleichen anklickbaren Projektordnern und Clipansicht wie Team Cloud |
| 49 | Erledigt | Arbeitsbereich-Reiter im Schnittstudio kompakter gestalten |
| 50 | Erledigt | Intelligente Werkzeuge, Markierungen, Kommentare, Schnellzugriff und Filmeffekte einheitlich und platzsparend umgestalten |
| 51 | Erledigt | Leiste Medien/Vorschau/Schnitt/Werkzeug oben fixieren |
| 52 | Erledigt | Auswahl der Timeline-Spuren kompakter gestalten |
| 53 | Erledigt | Feinschnitt-Bedienfeld verkleinern |
| 54 | Erledigt | Veröffentlichte Schnittfassung direkt im Projekt Review ansehen |
| 55 | Teilweise | Im Projekt Review direkt zeitbezogene Wünsche, Änderungen, Kommentare, Musikvorschläge/Musikfreigaben und Schnittfreigaben erfassen |
| 56 | Teilweise | Veröffentlichte Schnittfassung mit exakt verknüpftem Schnittstand und zugehörigem Feedback wieder ins Schnittstudio übernehmen und weiterschneiden (keine stillschweigende Überschreibung). V20.55: zentraler Button und Einzelkommentar öffnen die gespeicherte verknüpfte Revision mit allen fünf Feedbackarten, Antworten, Änderungsstatus und Musikzustimmungen. Zeitmarken nur bei passender Timeline; nach Änderungen lesbare Referenz mit Aktualisierung. Rückkehr zur selben Videofassung ohne Überschreiben des lokalen Schnitts. Vor dem Öffnen Bestätigung und lokale Schnittdaten-Sicherung; Medien selbst nicht Bestandteil der Sicherung. Abbruch, fehlende Revision, geänderte Auswahl, parallele lokale Bearbeitung und Abruffehler lokal geprüft. Echte Cloud-Medien-Downloads, Mehrbenutzerbetrieb und automatisierte Export-Verknüpfung offen. |
| 57 | Teilweise | Realitätsnahe automatisierte End-to-End-Testumgebung |
| 58 | Teilweise | Projektweite Feedbackübersicht in Team Cloud |
| 59 | Teilweise | Kompakter Team-Review-Projekt-/Clipwähler |
| 60 | Teilweise | AVC B-Frames und HEVC-Demuxer |
| 61 | Teilweise | Variable und nichtganzzahlige Bildraten |
| 62 | Teilweise | Proxy-Cache nach Qualität und Bildrate versionieren |
| 63 | Teilweise | Segmentweise Encodierung und Streaming-Mux |
| 64 | Teilweise | Gerätespezifische Leistungsgrenzen |
| 65 | Teilweise | Offline-Audioencoding statt Echtzeit-Opus-Durchlauf |
| 66 | Teilweise | Cloud-/Geräte-Freigabematrix mit Belegen |
| 67 | Erledigt | Robustheit und Fuzz-Tests des Medien-Demuxers |
| 68 | Teilweise | Unabhängige Medien-Dateidiagnose vor Import |
| 69 | Erledigt | Abgleich von Container- und Bitstream-Farbsignalisierung |
| 70 | Teilweise | Tabübergreifende Proxy-Cache-Kohärenz und Konfliktmanagement |
| 71 | Teilweise | Persistente Render-Zwischenstände und sichere Auftragswiederaufnahme |
| 72 | Teilweise | Metadatenindex für speicherschonende Proxy-Cache-Verwaltung |
| 73 | Teilweise | Verifizierte Quellbildposition und deterministische Proxy-Bildfolge |
| 74 | Teilweise | Vollständige Integritätsprüfung des Render-Checkpoint-Manifests |
| 75 | Teilweise | Kontrollierte Audio-Crossfades in Zusatzspuren |
| 76 | Teilweise | Rhythmusnavigation, Metronom und transparente Rasterdiagnostik |
| 77 | Teilweise | Unabhängiger Referenzkorpus für musikalische Beat- und Downbeat-Qualität |
| 78 | Teilweise | Bibliotheksbasierte, fortlaufende Schnittfassungsnamen |

---

## Archiv bis V22.66

Alle folgenden Einträge beziehen sich auf frühere Fassungen. Die geprüften Dateigrößen, Versionsstände und Testergebnisse gehören zu den jeweils genannten Ausgaben.

# Phoenix Flames Editor – V22.66

14.12.2026 · Grundlage V22.65

78 Aufgaben · 21 erledigt · 55 teilweise · 2 offen · 57 verbleibend. Neu 0, neu erledigt 0, wiedereröffnet 0. 14 Vorschläge separat. Sechs Bereiche bearbeitet, keine Neubewertung einzelner Aufgaben.

| Bereich | Änderung |
| --- | --- |
| Menü | Schnellzugriff in der Timeline für Medien, Ton und Vorschau |
| Timeline | Sichtbereich auf Anfang, Abspielkopf oder Ende verschieben, ohne die Abspielposition zu ändern |
| Medienbibliothek | Kombinierbare Kurzfilter für fehlende Originale und unbenutzte Clips |
| Team Cloud | Lokale Dateinamensuche in den geladenen Kacheln mit Trefferzahl |
| Live-Vorschau | Fortschrittsbalken mit Restzeit beim Darüberfahren |
| Projekt Review | Vorige und nächste Fassung gemäß aktueller Listenreihenfolge, Such- und Projektfilter zurücksetzen |

Nur statische Syntaxkontrolle. Darstellung, Bedienung und Zusammenspiel mit dynamischen Ansichten bleiben ungeprüft. Keine Änderung an Export oder Audioverarbeitung. Bisherige Stände folgen.

---

# Phoenix Flames Editor – Master-Checkliste V22.65

14.12.2026 · Oberfläche und Bedienhilfe

78 Aufgaben · 21 erledigt · 55 teilweise · 2 offen · 57 verbleibend. Neu 0, neu erledigt 0, wiedereröffnet 0. Die 14 Vorschläge bleiben separat.

Vier Bereiche bearbeitet, ohne Änderung der Aufgabenbewertung

- Team Cloud – Werkzeugleiste, Upload und Tastaturfokus
- Schnittstudio – Aktionsleiste, Tonsteuerung und aufklappbare J-/L-Cut-Anleitung mit Zeitbalken
- Team Review – Navigation und aktive Auswahl
- Projektübersicht – Export hervorgehoben

Keine Funktionstests oder Sichtprüfung im Browser. Audioverarbeitung, Synchronisierung und Exportlogik unverändert. Alle nachfolgenden Testergebnisse gehören zu älteren Versionen.

---

# Phoenix Flames Editor – Master-Checkliste V22.64

Advanced Audio Workflow · 13.12.2026. 78 Aufgaben (21 vollständig, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge; 57 verbleibend. Keine Hochstufung/Wiedereröffnung. V22.57 bleibt stabile Rückfallversion.

- Audio-Edit-Workflow: J-/L-Cut mit präziser Verlängerung und Synchronisierung über bestehende A2–A4-Clipdaten. Grenzen, Sperren, Quellzuordnung und bestehende Relink-Regeln erhalten. 20 Einträge Metadaten-Cache; vorhandene Wellenformdaten aus Vorabdecode wiederverwendbar. Kein gemessener Gesamt-RAM-Vorteil.
- 67/67 Haupttests, 22/22 Zusatztests (11 Wiederholungen, 11 zusätzliche Prüfungen), 96 Syntaxprüfungen; 90 identische dekodierte Bild-MD5s; echter PCM- und WebM-Regressionstest; J/L-Positionen und L-Mix geprüft. Kein separater J/L-Export, keine MP4-/Live-Cloud-/Smartphone-Abnahme. Alle vier Arbeitsbereiche offline navigiert. Exportkern V22.50 unverändert, V22.63 vollständig rekonstruierbar. Keine produktiven Änderungen.
- Details, erster Testaufbaufehler und Einschränkungen im V22.64-Testbericht. Vorherige Checkliste folgt byteidentisch.

---

# Phoenix Flames Editor – Master-Checkliste V22.63

Independent Audio Editing · 12.12.2026. 78 Master-Aufgaben (21 vollständig, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 57 verbleibend. Keine Hochstufung oder Wiedereröffnung. V22.57 bleibt letzte bestätigte stabile Rückfallversion.

- Neuer Nutzerwunsch: Originalton unabhängig von V1 bearbeiten. Teilfortschritt: vorhandene A3/A4-Spuren nutzen; Quellbereich und Projektposition übernehmen, nur V1-Cliplautstärke auf 0 setzen. Exaktes Wiederverknüpfen möglich. Vorhandene Mehrspur-Operationen und Wellenform wiederverwendet. Einschränkungen: Tempo 1×, freie Spur mit gleichem Mixer, kein Solo, Quelle bis 64 MiB/300 s, separat dekodierbarer Ton; Wiederverknüpfen nur exakt ausgerichtet ohne Blenden/Keyframes. Kein echtes Audio-Extraktionsfile, keine Änderung der Originaldatei. Audio endet spätestens am Projektende. Die 40-Clip-Grenze der Zusatzspuren bleibt.
- Entwicklungstest 50/50: tatsächlicher Offline-Browser mit Test-UUID-Shim, echte synthetische VP8/Opus-Datei, tatsächlicher Offline-Mix, Renderer und unabhängige FFmpeg-Dekodierung. 288.000 PCM-Werte verglichen; max. absolute Abweichung 1,54e-20; 90/90 dekodierte Videobilder übereinstimmend; kombinierte WebM-Datei nach Audioedit 3 s, 90 VP8-Frames, 50 Opus-Pakete, 144.000 Stereo-Sampleframes bei 48 kHz. Kein nativer Smartphone-MP4-/Live-Cloud-Nachweis; keine finale Präsentationsfreigabe.
- Export-Freeze: ursprüngliche V22.62 vollständig rekonstruierbar; 90 V22.50-Skripte nach Abzug der bisherigen Cloud-Brücke und zweier neuer UI-/Edit-Brücken identisch. 95/95 Syntaxprüfungen. Kein Encoder-, Offline-Mix-, Muxer- oder Renderalgorithmus geändert; bewusst veränderte Projektdaten (Cliplautstärke/Mehrspurclips) werden vom vorhandenen Kern verarbeitet. Keine produktiven Änderungen.
- Erster Test scheiterte an einem bisher nicht global zugänglichen UI-Drag-Zustand; additive schreibgeschützte Schnittstelle ergänzt. Ein Audio-Testfenster überlappte den unveränderten Folgeclip; Messfenster korrigiert, keine Engine-Änderung. Mobile Tests zunächst falscher Tab, Wiederholung auf tatsächlichem Edit-Tab erfolgreich. Keine vorgetäuschten Geräteprüfungen.

---

# Phoenix Flames – V22.62 Cloud Fullscreen Hotfix (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 57 verbleibend. V22.57 bleibt praktisch bestätigte Rückfallversion.

- Neuer Praxisbefund: Hochformatvideo in Cloud-Vollbild auf Smartphone stark verkleinert (Screenshot 1000112829.jpg). Korrektur ausschließlich über ergänzende, auf `.pf1802surface:fullscreen` im Cloud-Bereich beschränkte CSS-Regeln. Vollbildfläche ohne Vorschau-Höhenlimit, Originalseitenverhältnis (contain), Bedienelemente unten, Hover-Transition im Vollbild deaktiviert. Keine Eingriffe in Wiedergabe-, Medien-, Schnitt- oder Exportlogik. Interne Versionsanzeige bewusst weiterhin V22.61, um keinen Skriptblock zu ergänzen oder zu ändern.
- 19/19 gezielte Prüfungen (4 Integrität, 15 Browser). Native Chromium-Vollbild-API in isoliertem Markup mit originalen CSS-Blöcken, drei synthetischen WebM-Videos und fünf Viewports; Vorher/Nachher und Rückkehr zur normalen Kartenansicht geprüft. 94/94 Vorgängerskripte byteidentisch, V22.50 89/90 direkt und 90/90 nach Abzug der unveränderten historischen Papierkorb-Brücke. V22.61 komplett rekonstruierbar durch Entfernen des ergänzenden CSS. Erster Lauf 18/19, Desktop-Transition korrigiert, Wiederholung 19/19. Kein echter Smartphone-/Live-Cloud-/Exporttest, keine produktiven Änderungen. Keine Status-Hochstufung. Alle vorherigen Erkenntnisse folgen unverändert.

---

# Phoenix Flames – V22.61 Unified Design & Presentation Readiness (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 57 verbleibend. V22.57 bleibt praktisch bestätigte Rückfallversion (7/7). V22.61 Präsentationskandidat; keine neue Geräteabnahme.

- 80/82/84: einheitliche Bedienflächen, Ecken, Abstände und Fokus für ausgewählte Cloud-/Review-/Projektaktions-Steuerungen; mobile Eingabeschrift 16 px, SVG-Liniensymbole für die vier Studio-Hauptaktionen. Original-Listener, IDs und Aktionen erhalten. Dekorative Studio-Tagline und redundant einführender Projekt-Review-Text ausgeblendet; Cloud-Upload-Hinweis vereinfacht, Limits und Frist erhalten. Dialoge für Papierkorb, Umbenennen und Öffnen angepasst, Sicherheitsinformationen erhalten. Kein Eingriff in Timeline, Canvas, Vorschau, Medienlogik, Exportdialog oder Renderroutinen.
- Integrität: V22.60 vollständig byteidentisch rekonstruierbar, 93/93 Vorgängerskripte identisch; V22.50 89/90 direkt, 90/90 nach Entfernung der bestehenden V22.57-Papierkorb-Brücke. 94/94 Inline-Syntaxprüfungen. 75/75 Prüfungen (5 Integrität/Syntax, 70 Browser) nach explizitem synthetischem Schnittfassungszustand für Projekt Review. Vier Bereiche und ausgewählte Dialoge/Steuerungen bei fünf Breiten; Export-Navigationsklick zur originalen Produktionsansicht bestätigt. Vollständiges Dokument offline mit UUID-Testshim initialisiert, Netzwerk blockiert, ausgewählte Zustände simuliert, keine unbehandelten Seitenfehler. Kein realer Export, keine Live-Cloud-Abnahme, keine produktiven Änderungen. Details im Testbericht.
- Präsentation: vor Freigabe realen Smartphone-Export, Cloud, Papierkorb, Feedback und Projekt Review erneut testen; V22.57 als Rückfall. 0 neue vollständig abgeschlossene Master-Aufgaben, 0 Wiedereröffnungen. Alle bisherigen Praxisbefunde und Vorschläge folgen byteidentisch.

---

# Phoenix Flames – V22.60 Clean Workspace (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 57 verbleibend. V22.57 bleibt praktisch bestätigte Rückfallversion (7/7 Nutzerbestätigung). Kein vollständiger V22.58/V22.59/V22.60-Gerätenachweis.

- 80/82/84: Auf Mobilgeräten alte doppelte Team-Review-Überschrift, Auswahlanzeige und Wechsel-Schaltfläche nur bei vorhandener neuer Videoauswahl ausblenden; vorhandene Cloud-Verknüpfung, Projektwahl und Clip-Liste bleiben. Korrektur des nach Einfügung der Review-Navigation nicht mehr zutreffenden first-child-Selektors. Aktiver Name nur bei sichtbarer aktueller Videokarte nicht nochmals in der Schnellnavigation anzeigen. Drei kompakte Schnellzugriffe bleiben.
- Projekt Review: Projektfilter und Historienfilter standardmäßig in einem Klappbereich; aktive Filter gekennzeichnet; keine Veränderung der Auswahl oder Filterwerte. Bestehende Fassungsauswahl, Listensteuerung, Schnittstand öffnen, Publizieren, Feedback und Freigabe bleiben. Überflüssige Bereit-Meldung mobil ausgeblendet, Fehler-/Lade-/Leerzustände in der Darstellung nicht zusätzlich ausgeblendet.
- Studio: Autosave und Versionen standardmäßig eingeklappt; bestehende Checkbox, Status und Bedienlogik unverändert; Speichern, Öffnen, Export und Teilen bleiben direkt erreichbar. Überflüssige Werkzeuge-Überschrift mobil ausgeblendet. Export-/Timeline-/Canvas-/Audio-/Medienlogik und Export-Einstellungen nicht bearbeitet. Desktop-Darstellung behält Originalsteuerungen.
- Nachweis: V22.59 vollständig byteidentisch durch Entfernen der neu angehängten CSS- und JS-Blöcke rekonstruierbar. 92/92 Vorgängerskripte direkt unverändert. V22.50: 89/90 direkt, 90/90 nach Entfernen der unveränderten V22.57-Papierkorb-Brücke; 93/93 Skript-Syntaxprüfungen. Insgesamt 42/42 Prüfungen (5 Integrität/Syntax, 37 Browser-Prüfungen); 4 mobile Breiten und 1 Desktop-Breite. Vollständiges Inline-Dokument offline initialisiert mit UUID-Testshim, Netzrequests blockiert, Sichtbarkeit/Status teilweise simuliert; keine unbehandelten Seitenfehler. Native Navigation administrativ blockiert. Keine Live-Cloud-/Smartphone-/Exportabnahme, keine produktiven Änderungen.
- 0 neue vollständig abgeschlossene Master-Aufgaben; 0 Wiedereröffnungen; kein künstlicher Fortschritt. Alle früheren Praxisbefunde und Vorschläge folgen byteidentisch.

---

# Phoenix Flames – V22.59 Cloud Cleanup & Simplified Media View (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge. Historischer Masterstand unverändert; 57 verbleibend. V22.57 bleibt praktisch bestätigte Rückfallversion.

- Neuer Praxisbefund V22.58 (Screenshots 1000112820/1000112821): Nutzer empfindet Suchfelder, Projektübersicht, Speicherstatistik, erklärende Texte, Uploaderfilter und Reset in der Cloud als unnötig; Entfernung ausdrücklich bestätigt. Keine vollständige V22.58-Praxisabnahme.
- 80/82/84: Zusatzstatistik und zusätzliche Filter aus dem UI-Skript entfernt. Ursprüngliche Suche, Medienbibliothek-Überschrift und Projektfilterleiste ausschließlich im Cloud-Ansichtsmodus per CSS ausgeblendet. Sortier-/Listenansicht, Medienkarten und Projektzuordnung pro Karte erhalten. Papierkorb als 44px Symbol in bestehender Toolbar, Wiederherstellung weiterhin möglich; kein JSON. Sicherheitshinweise nur im Löschdialog bzw. geöffneten Papierkorb.
- 79: Eigentümerprüfung und Cloud-Brücke unverändert, keine physische Löschung oder Speicherfreigabe. Kein neuer Datenbank-/Storage-/Website-Eingriff.
- 25/25 isolierte UI-Prüfungen mit Original-CSS und simuliertem Backend bestanden, einschließlich vier Bildschirmbreiten, Löschung/Wiederherstellung, Netzwerkfehler und Kontowechsel. 91/92 Skriptblöcke der V22.58 byteidentisch, nur UI-Zusatz geändert. 89/90 Originalskriptblöcke V22.50 byteidentisch, 90/90 nach Entfernen der bestehenden Cloud-Brücke. Syntaxprüfung erfolgreich; vollständiger Anwendungs- und Smartphone-Exporttest offen.
- Keine neue vollständig abgeschlossene Master-Aufgabe, keine Statushochsetzung. Der V22.58-Filter-/Speicher-UI-Ausbau wird auf Nutzerwunsch nicht weiter angezeigt. Alle früheren Praxisbefunde und Vorschläge folgen byteidentisch.

---

# Phoenix Flames – V22.58 Advanced Media Management (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge. Keine Hochstufung; 57 verbleibend, historischer Masterstand. Alle früheren Praxisbefunde und Vorschläge folgen byteidentisch.

- Praxisabnahme: Nutzer bestätigt Smartphone-Praxistest V22.57 vom 12.12.2026 (7/7 laut Bestätigung), einschließlich Papierkorb, Wiederherstellung und Export. V22.57 neue stabile Rückfallversion. Mehrkontenprüfung offen.
- 79: Papierkorb-Metadaten, Speicheraufteilung; endgültige Löschung als isolierter, nicht produktiver Protokoll-Prototyp mit 19/19 Tests. Physische Löschung, Freigabe und persistente serverseitige Wiederaufnahme offen; keine echten Nutzerdaten gelöscht.
- 80/84 und Medienverwaltung: Uploader-/Textfilter, Projekt-Trefferzahlen, 44px Eingaben, Speicherübersicht auf Basis bekannter Originalgrößen. 27/27 isolierte UI-Prüfungen. Live-Praxis V22.58 offen.
- Export-Freeze: 91/92 V22.57-Skripte unverändert, nur UI-Ergänzung geändert; 89/90 V22.50-Skripte byteidentisch, 90/90 nach Entfernen der bestehenden Cloud-Brücke. Kein neuer nativer Geräteexport. Keine produktiven Änderungen.
- Neue vollständig abgeschlossene Master-Aufgaben 0; Wiedereröffnungen 0; übrige Vorschläge unverändert.

---

# Phoenix Flames – V22.57 Owner Delete (12.12.2026)

78 Master-Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge. Keine Hochstufung; 57 verbleibend. Alle vorherigen Praxisbefunde und Vorschläge folgen unverändert.

- 79: Wiederherstellbarer Team-Papierkorb mit produktiver RLS-Migration nach ausdrücklicher Freigabe. Eigene Uploads verschieben/wiederherstellen; Originale und Feedback bleiben erhalten. Physische Löschung und Speicherfreigabe weiterhin offen. 13 isolierte UI-Tests bestanden; Live-Frontend/Mehrkontenprüfung offen.
- Export-Freeze: 89/90 Originalskripte byteidentisch, ein Skript nur um separaten Auth-Bridge ergänzt; nach Entfernung 90/90 identisch. Originalexportfunktionen unverändert; tatsächlicher Geräteexport offen.
- Neue Praxisbeobachtung: alter Prüfauftrag auf dem Smartphone sichtbar, Benutzer wünscht Eigentümer-Löschung ohne JSON.

---

# Phoenix Flames – V22.56 Team Cloud & Workflow Upgrade (12.12.2026)

Export-Freeze: V22.50 vollständig rekonstruierbar; 90/90 Originalskriptblöcke und 91/91 V22.55-Blöcke byteidentisch. Nur neue UI-Ergänzungen. Historischer Masterstand 78 Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge 79–92. Keine neue vollständig abgeschlossene Master-Aufgabe, keine neue formale Aufgabe, keine Wiedereröffnung. 57 verbleibend laut historischem Stand; zurückgestellte Exportzweige weiterhin nicht aktiv.

- 79: Papierkorb-Symbol und nichtdestruktiver Löschprüfauftrag umgesetzt. Endgültige Löschfunktion, serverseitige Abhängigkeiten, Berechtigungsprüfung, Papierkorb/Wiederherstellung und Speicherfreigabe offen. Keine vorgetäuschte Löschung.
- 80/84: neue mobile Ordnerübersicht und 44px-Aktionsflächen; vier isolierte Layoutprüfungen bestanden.
- Medienverwaltung / Review: Bestandsordner mit Videozahl und Größenübersicht, bestehender Filter-Schnellzugriff, Hinweis auf leere Ansicht. Schnellnavigation zu Video, Feedback und Auswahl, sichtbare Review-Revisionsbezeichnung. Bestehende Datenlogik unverändert.
- 81–83/85–92: unverändert zurückgestellt; keine Änderung am Exportkern, kein Rust/WASM-Umbau.
- 22/22 isolierte Browserprüfungen, 91 Syntaxprüfungen. Kein neuer nativer Export und keine Live-Cloud-Abnahme; keine produktive Website-/Datenbankänderung. V22.50 bleibt Rückfallversion, V22.55 unverändert erhalten.

---

# Phoenix Flames – V22.55 UI Recovery / Export Freeze (12.12.2026)

**Verbindliche Basis: V22.50.** Nutzer bestätigt am 12.12.2026 erneut funktionierenden Export und subjektiv gute Optik. Keine objektive neue Qualitätsmessung. V22.51–V22.54 bleiben als separate historische Entwicklungszweige erhalten; deren Exportänderungen sind bewusst nicht in V22.55 aktiv. Die Analyse des Versionsvergleichs zeigt überwiegend Exportänderungen und Versionskennzeichnungen. Keine Änderung der bestehenden JavaScript-Logik, Standardformate, Medien-, Audio-, Farb-, Encoder-, Muxing- oder Renderfunktionen. Der gesamte alte HTML-Quelltext ist durch Entfernen ausschließlich des neuen UI-Blocks byteidentisch rekonstruierbar.

## Aktiver Stand / neue Teilkorrekturen
- Vorschläge 80/84: mobile Cloud-Karten, lange Titel, größere Umbenennen- und Aktionsschaltflächen; bei <=400 px einspaltige Karten; Sicherungspunktfeld und Buttons umbrechen. Reine CSS-Änderungen, keine neue Cloud-Operation.
- 79: Schnell-Löschen bleibt offen. Kein verifizierter vollständiger Cloud-Löschworkflow für Video, Metadaten, Feedback und Referenzen im Ausgangscode; keine produktive Datenbank-/Websiteänderung, kein vorgetäuschtes Löschsymbol.
- 81–83: Exportbezogene UI-/Statusänderungen aufgrund Export-Freeze bewusst zurückgestellt. 85–92 weiterhin Vorschläge.
- Die historischen Teilfortschritte der Exportzweige sind dokumentiert, aber nicht als aktive V22.55-Funktionen zu verstehen. Die bisherigen 21/55/2 sind der historische Masterstand; keine neue Hochstufung. 78 Aufgaben und 14 Vorschläge vollständig erhalten; 57 nicht vollständig abgeschlossen laut bisherigem Stand. Neue Geräteabnahme bleibt offen.

## Prüfung
90 ursprüngliche Skriptblöcke identisch, 90 nichtleere Inline-Skripte einschließlich neuem Versionslabel syntaktisch bestanden, neue CSS-Regeln geparst. Vier isolierte Chromium-Layouttests mit Original-CSS und neuen Regeln bei 360/390/412/823 px bestanden (kein horizontaler Überlauf, Eingabefeld innerhalb Container, Umbenennen-Schaltfläche >=44 px). Vollständige Navigation zur App in Chromium administrativ blockiert; kein neuer vollständiger App-/Cloud-/Exporttest. Keine produktive Änderung. V22.50 bleibt unveränderte Rückfallversion.

---

# Phoenix Flames – V22.54 Memory Safety & Render Recovery (12.12.2026)

**Verbindlicher Masterstand:** 78 Aufgaben: 21 abgeschlossen, 55 teilweise, 2 offen. 14 Vorschläge (79–92) bleiben separat. 0 neu abgeschlossen, 0 wiedereröffnet. Neue Teilkorrekturen in Speicher, Audio, Encoder, Segmentierung und Recovery; kein bestätigter Gerätefix. Die gesamte V22.53-Liste inklusive sämtlicher Praxisbefunde und Erweiterungsvorschläge folgt byteidentisch.

| Bezug | V22.54 – implementierte Teilkorrekturen | Noch erforderlich |
|---|---|---|
| Speicher, Medien, Audio | Gemeinsames 128-MiB-PCM/Eingangsbudget, Stereo-Vorschätzung und tatsächliche Kanalprüfung; Offline-Metadatenfallback begrenzt; Sperre für nicht abgeschlossene native Audiooperation; AAC-Queue maximal 4. | Native Audio-/RAM-Messung, lange/mehrkanalige Quellen, Fehler am Smartphone. |
| 9/12/17/38, Segmentierung | H.264-Byte-Arrays in versiegelten Blob-Gruppen, Zeitstempel/Reihenfolge/Budget sofort prüfen, kontinuierliche Encoderinstanz, Bereinigung. Muxvergleich echter externer Pakete: 120 Videobilder, 189 AAC-Pakete, byteidentische Dateien und FFmpeg-Hashes. | Nativer Edit-Export, unabhängiger Originalvergleich, reale RAM-Messung, 4K. |
| Recovery | Neustart mit Bestätigung ab Bild 1, alte Diagnose lesbar, Segment-/Audiopufferdaten. Vorhandene VP8-Proxy-Checkpoint-Logik erhalten. Kein persistenter MP4-Checkpoint. | Projektidentität, Keyframe-Grenzen, kompatible Encoder-Konfiguration, persistente MP4-Wiederaufnahme und echte Unterbrechungstests. |

91 Syntaxprüfungen, 20 neue gezielte VM-/DOM-Testdouble-Tests, 23 frühere isolierte Tests erneut bestanden. Browser-Navigation blockiert; 0 vollständige neue Editor-Exporte. Keine produktive Website-/DB-Änderung. V22.53 als Rückfallversion erhalten. Keine Hochstufung.

---

# Phoenix Flames – V22.53 Export Stability & Recovery (12.12.2026)

**Verbindlicher Masterstand:** 78 Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 14 zusätzliche Vorschläge 79–92 weiterhin separat. Keine Hochstufung, kein bestätigter Gerätefix. Alle bisherigen Praxisbefunde und Abschlusskriterien folgen unverändert byteidentisch.

| Bezug | V22.53 – implementierter Teilfortschritt | Noch erforderlich |
|---|---|---|
| Quellbildnachweis (9/12/17/38) | Bereits geladene Zielposition ohne bestätigten Callback zunächst verlassen, dann erneut anfordern; 700/1500 ms Beobachtungsfenster; abbrechbare doppelte Bildbereitstellung (3 s); Widerspruch und dritte fehlende Bestätigung wie zuvor ablehnen. | Native Geräte-Callbacks, echte Bildfolge/Qualität. |
| Speicher und Medien (17/38; Vorschläge 88/91) | Range-Leser für Blob-Metadaten mit exakten Content-Range- und Längenprüfungen, begrenzter alter vollständiger Blob-Pfad bei inkompatiblen Range-Antworten. Originalindex über korrekten simulierten Range-Zugriff: 12.177 von 7.743.806 Bytes, 373 identische Positionen. | Browserkompatibilität, Speicherprofil, größere Dateien; 256-MiB-Indexgrenze unverändert. |
| Encoder/Audiostabilität | Auflösungsabhängige Queue-Grenze (1080×1920: 3), vor Encode abwarten, Fehler und geschlossenen Encoder erfassen; Stillstand 15 s, Gesamtwartezeit 45 s; Ausgabe-Callback-Ausnahmen erfassen. BufferSource-Konfiguration korrekt kopieren. Verifiziert tonlose MP4-Videoquellen im Offline-Mix akzeptieren; andere Dekodierungsfehler nicht verschweigen. | Nativer H.264/AAC-Export, Audio- und Bildvergleich, tatsächlicher RAM. |
| Recovery | MP4-Startbild-Warmup entfällt; optionaler Dateiname auf 3 s begrenzt, Standardname wenn nötig; Diagnose ergänzt Gesamtlaufzeit und geschätzten Gerätespeicher; V22.52-Bericht lesbar. | Nutzerabnahme, vollständige segmentierte/persistente Renderwiederaufnahme bleibt offen. |

91 Inline-Syntaxprüfungen bestanden; 23 gezielte Node-Tests (17 Range/Queue/Paint/Dateiindex, 6 simulierte Quellbildprüfungen) bestanden. Kein neuer vollständiger Browser-Export: Navigation zu lokaler HTML-Datei durch Testumgebung blockiert (ERR_BLOCKED_BY_ADMINISTRATOR). Kein Qualitätsnachweis durch neue Exportdatei. Keine produktive Website-/Datenbankänderung. V22.52 als Rückfallversion erhalten. 14 Vorschläge weiterhin zurückgestellt.

---

# Phoenix Flames – V22.52 Export Recovery (12.12.2026)

**Status:** 78 verbindliche Master-Aufgaben unverändert (21 abgeschlossen, 55 teilweise, 2 offen laut V22.51). Keine Hochstufung. Vorschläge 79–92 bleiben separat, nicht als validierte oder abgeschlossene Aufgaben gezählt.

- Neuer Praxisbefund: Export startet und bricht ohne Ergebnis ab. Ursache am Mobilgerät unbekannt.
- V22.52: MP4-Präzision benötigt beim Start keinen Echtzeit-AudioContext mehr; Offline-Tonmix und AAC bleiben erhalten. Startbild mit begrenzter Wartezeit. Lokale Exportdiagnose speichert Phase, Bildnummer, Einstellungen, Fehler und unterbrochenen Lauf. Keine Qualitätsgrenzen gelockert. Kein automatischer Formatwechsel.
- Prüfung: JavaScript-Syntax bestanden; sieben VM-Fälle (Vorprüfung, Fehler, Abbruch, Wrapper-Ausnahme, Erfolg, Nachprüfungsausnahme, unterbrochener Lauf) bestanden. Kein echter Browserexport: Testnavigation durch Umgebung blockiert. Gerätetest, Ursachenbestätigung und unabhängiger Exportvergleich offen. Keine Website-/DB-Änderung.
- Neue Vorschläge 79–84 (Cloud-Löschen, mobile UI, Status, technische Einstellungen, Exportzentralisierung, responsive Felder) und 85–92 (RustyFiles, WASM, Entkopplung, Speicher, Workers, GPU, Cache, Vergleichsmessungen) bleiben zurückgestellt. Diagnose ergänzt vorhandene Exportaufgaben.

---

# Phoenix Flames Editor – Master-Checkliste V22.51

Export Engine Rebuild · 11.12.2026. Qualitätskritische Arbeit priorisiert. Vollständige V22.50-Masterliste folgt byteidentisch. 78 Aufgaben (21 abgeschlossen, 55 teilweise, 2 offen), 38 bisherige Praxisbefunde und alle Abschlusskriterien erhalten. Keine Hochstufung. Neue Praxisbeobachtungen werden als Ergänzungen zu bestehenden Themen dokumentiert, nicht als neue abgeschlossene Aufgaben.

| Bezug | V22.51 – Teilfortschritt und neue Praxisbeobachtung | Noch erforderlich |
|---|---|---|
| 9/12/17/38, PT-01/02/04 | Echtes HEVC-Original (373 CFR-Bilder) und echter V22.50-Export: 51 Intervalle mit >5 ms Abweichung, 60 nahegleiche Nachbarpaare, 60 wiederholte/57 übersprungene Zuordnungen (heuristisch); fragmentiertes MP4, nicht aus festem stts-Präzisionsmuxer. Neu: MP4-Präzision als Standard bei neuen Projekten ohne explizite Formatwahl, bisherige Echtzeitoptionen ausdrücklich Entwurf. Geprüfte Quellindex-Auswahl trotz kurzer, durch MP4-Movie- und Audio-Trackdauer belegter Differenz; Endbildhalten begrenzt und gezählt. | Neuer realer V22.51-Geräteexport mit exakt dokumentiertem Format, Bewegung, Quellbildzuordnung, keine unbeabsichtigten Wiederholungen. Vollständiger nativer sequenzieller Edit-Render offen. |
| 26/69, PT-03/04 | Helligkeitsvergleich Quelle/Canvas vor Encoding ergänzt; externer BT.709-Referenzvergleich zeigt nahezu gleiche Helligkeit. V22.50 tatsächlich deutlich dunkler. Keine pauschale Korrektur von Gamma, Pegel oder Farbe ohne Beleg. | Projektlook und native Browser-Farbpipeline isoliert prüfen; HDR/HLG/D-Log M separat; tatsächlicher Geräteexport. |
| 65, PT-05/07 | Alter Export: 59,625 ms Tonversatz zum Original in sechs Korrelationsfenstern; kein daraus direkt abgeleiteter A/V-Versatz. Externes AAC im realen Editor-Mux: 0 ms gemessener relativer Tonversatz in sechs Fenstern bei 8 kHz Abtastung. | Nativer AAC-/Offline-Mix, A/V-Ereignistests, 4K. |
| 17/38 | Smart Render Machbarkeit: externes verlustfreies Remuxing des ganzen Originals, 373/373 volle dekodierte Frame-MD5 identisch, dekodierter PCM-Hash identisch. HEVC-Schlüsselbilder bei 0/4/8/12 s. Externe H.264-Neukodierung und realer Editor-Mux mit extern kodierten Paketen verglichen. | In-App-Smart-Render für geeignete, exakt verifizierte Projekte erst nach eigenem Integrationsnachweis; beliebige nicht-keyframegenaue Schnitte, Tonmix, Übergänge/Effekte sind nicht verlustfrei remuxbar. |
| 8/29/30, bestehende Praxisbefunde zur Timeline | V22.50: Teilen/Löschen und unabhängiges Anfassen vom Nutzer bestätigt; Übergang stockt, V1 nicht nach rechts über Projektende mit Lücke verschiebbar. | Freie Positionen/V1-A1-Kopplung und Übergänge später prüfen; kein nicht qualitätskritischer Umbau in V22.51. |
| 7/20/29/40, Wiederherstellung | Nutzer meldet fehlende Vorschau nach Wiederöffnung. Ursache noch unbestätigt (Layout/Medien/Dateizugriff). | Gesonderte reproduzierbare Geräteprüfung; keine Daten löschen, kein behaupteter Fix. |
| 27/30/31/34, PT-35 | Akzeptierte mobile Anordnung und zentrale Clip-/Auswahl-/Audio-/Visual-Cores byteidentisch. | Weitere reale Geräteabnahme. |

26 neue gezielte Prüfungen, 316 ausgewählte historische Regressionen, 89 Inline-Syntaxprüfungen. Drei neue Vergleichsausgaben mit dem echten Original verglichen (zwei externe FFmpeg-Dateien, eine Ausgabe des tatsächlichen Editor-Muxers mit extern kodierten Paketen). Kein nativer Browser-Render: erneuter Chromium-Start administrativ blockiert. Alle Status unverändert, V22.50 bleibt Rückfallversion. Website/Datenbank unverändert. Keine Freigabe der Exportqualität ohne Geräteabnahme.

---

# Phoenix Flames Editor – Master-Checkliste V22.50

Final Presentation Candidate · 11.12.2026. Vollständige Fortführung V22.49; Vorgängerdokument folgt byteidentisch. 78 Aufgaben, 21 erledigt, 55 teilweise, 2 offen; 57 verbleibend, 26,9 % vollständig abgeschlossen. Alle 38 Praxisbefunde unverändert. Keine Hochstufung, kein neues Abschlusskriterium.

| Bezug | V22.50 Teilfortschritt | Weiterhin erforderlicher Nachweis |
|---|---|---|
| 12/13/17/38, PT-01/02/04/37 | AAC/H.264/VP8-Konfigurationsprüfung je 5 s begrenzt; Abbruchsignal im Export und nativen MP4-Prüflauf weitergereicht. Normale Codec-Fallbacks erhalten. | Native Geräte-Exporte, Warnungen, Bildfolge, tatsächliche Dauer, Neustart nach Abbruch |
| 65, PT-05 | Offline-Tonquellen öffnen/lesen je 30 s begrenzt; klassischer Musikimport mit Prüf-/Lese-/Dekodier-Zeitlimits, bisheriger Musikstand bei Timeout erhalten | Reale Audio-APIs und A/V-Ereignisabnahme, große/langsame Projekte, keine automatische Tonersatz-Ausgabe |
| 20/22/40/71/74, PT-38 | Lokale Hintergrundmusik: Prüfung/Lesen/Dekodierung begrenzt, fehlende Musik wird auch nach erfolgreicher Video-Wiederherstellung angezeigt; veraltete Übernahme abgewiesen | Tatsächlicher Browser-Neustart, Wiederöffnung derselben Datei, Speicher-/IDB-/Geräte-/Mehrtab-Prüfung, keine finale MP4-Wiederaufnahme |
| 27/30/31/35, PT-35 | Statisches Markup und CSS bis auf Versionsanzeige unverändert; ausgewählte Bedienregressionen bestanden | Physische Touch-, Auswahl- und Layoutabnahme offen |
| Übrige IDs, insbesondere PT-03/06/07 | Keine Statusänderung, unabhängige H.264-/VP8-Fixtures erneut dekodiert | Original-/Export-Farbvergleich, 4K/HEVC/HDR, native Encoder, praktische Qualitätsabnahme |

38 gezielte Prüfungen (10 reproduzierte Altfehler + 28 Schutz-/Normalfallprüfungen), 278 ausgewählte Regressionen, 89 Syntaxprüfungen und 2 unabhängige Medienprüfungen. Kein End-to-End-Geräte- oder Live-Cloud-Nachweis. Chromium-Start erneut administrativ blockiert. Neue Schutzgrenzen sind nicht gerätespezifisch kalibriert und beenden native Vorgänge nicht zwangsweise. Keine produktive Cloud-/Website-/DB-Änderung. V22.49 bleibt Rückfall. Ab jetzt echte Präsentationsabnahme priorisieren; keine künstliche Versionssteigerung.

---

# Phoenix Flames Editor – Master-Checkliste V22.49

Resource Lifecycle & Fault Recovery · 10.12.2026. Vollständige Fortführung V22.48; Vorgängerdokument folgt byteidentisch. 78 Aufgaben (21 erledigt, 55 teilweise, 2 offen), 38 Praxisbefunde, 57 verbleibend, 26,9 % vollständig abgeschlossen. Keine Hochstufung.

| Bezug | V22.49 Teilfortschritt | Weiterhin erforderlicher Nachweis |
|---|---|---|
| 12/13/17/38, PT-01/02/04/37 | Exportvorbereitung mit begrenztem AudioContext-Resume und Abbruchsignal; tatsächlicher Export-Orchestrator im Testdouble nach Timeout freigegeben, zweiter Durchlauf stellt Ergebnis bereit | Reale Browser-/Geräteexporte und Abbruch-/Neustartzyklen, echte Ausgabedatei, Dauer, Bildfolge, Warnungen |
| 65, PT-05 | Offline-Mix-Dekodierung 45 s, Rendering 60 s, AudioContext-Resume 5 s, dediziertes Close 3 s begrenzt; WebM startet nach nativem Timeout nicht automatisch einen parallelen Audio-Fallback; Echtzeit-Fallback gibt auch teilweise geklonte Spuren frei | Reale Audio-APIs, ausreichend lange/komplexe Projekte, A/V-Sync, tatsächliche Ressourcenfreigabe |
| 71/73/74 | Innerer Proxy-Audio-Fallback: Freigabe unabhängig von Track-Stop-Fehler, Referenzen vor await zurückgesetzt, Close begrenzt; kein automatischer zweiter Versuch bei nicht bestätigter Freigabe. 18 Recovery-Regressionen erhalten | Reale Browser-/IDB-/Quota-/Mehrtab-Tests, Proxy-Ton und Ressourcen; kein finaler MP4-Resume |
| PT-35 sowie PT-16–19/24–28 | Bestätigte mobile Anordnung und bisherige Schnitt-/Clip-/Visual-Cores unverändert, ausgewählte UI-Regressionen bestanden | Praktische Handyabnahme der noch offenen Funktionen |
| Übrige IDs, insbesondere PT-03/06/07 | Keine Statusänderung; H.264-/VP8-Fixtures erneut unabhängig dekodiert | Original-/Export-Farbvergleich, 4K/HEVC/HDR, native Encoder, praktische Qualitätsabnahme |

40 gezielte Prüfungen (10 reproduzierte Altfehler, 30 neue Schutz-/Integrationsprüfungen), 238 ausgewählte Regressionen (206 aus V22.48 plus 32 V22.48-Fehlerprüfungen), 89 Inline-Syntaxprüfungen, 2 unabhängige Medienprüfungen. Lokaler Chromium-Start mit gesperrtem Netzwerk erneut durch ERR_BLOCKED_BY_ADMINISTRATOR verhindert. Testdoubles und Medien-Fixtures ersetzen keine Geräteabnahme. Kein gemessener RAM-/Performancegewinn. Begrenztes Warten beendet die Browser-API selbst nicht zwingend; keine allgemeine Garantie für alle nativen Aufrufe. Neue Zeitlimits können auch sehr langsame, ansonsten gültige Projekte abbrechen; auf Zielgeräten prüfen. Keine produktive Cloud-/Website-/DB-Änderung. V22.48 unverändert als Rückfallversion.

---

# Phoenix Flames Editor – Master-Checkliste V22.48

Presentation Readiness & Stability · 10.12.2026. Vollständige Fortführung V22.47; Vorgängerdokument folgt unverändert. Alle 78 Aufgaben (21 erledigt, 55 teilweise, 2 offen) und 38 Praxisbefunde erhalten. 57 verbleibend, 26,9 % abgeschlossen. Keine Hochstufungen.

| Bezug | V22.48 Teilfortschritt | Weiterhin erforderlicher Nachweis |
|---|---|---|
| 12/13/17/38, PT-01/02/04/37 | MP4/WebM: Encoder-Lebensdauer bei Initialisierung, Render- und Aufräumfehlern abgesichert; ursprüngliche Fehlermeldung bleibt erhalten | Reale Browser-/Geräteexporte, Abbruch/erneuter Export, Dauer, Bildfolge und Warnungen |
| 65, PT-05 | Echtzeit-Opus-Hilfspfad: Kontext auch nach gescheiterter Knotenerzeugung schließen, Tracks unabhängig stoppen | Native AudioContext-/Encoder- und Geräteabnahme, A/V-Sync |
| 71/73/74 | Offline-Proxy: äußere Medien-/Canvas-Freigabe unabhängig von einzelnen Fehlern; QC-URL-Freigabe ebenfalls unabhängig; 18 Recovery-Regressionen | Reale Speicher- und Ressourcenfreigabe, Neustart, Quoten-/Mehrtab-Prüfung; kein finaler MP4-Resume |
| PT-35, PT-16–19/24–28 | Bestätigtes Layout und zentrale UI-/Clip-/Visual-/Audio-/Selection-Skripte byteidentisch, Regressionen bestanden | Keine neue Handy- oder Mehrgeräteabnahme |
| PT-03/07 | 12 H.264-Bilder extern dekodiert, BT.709 Limited; bisherige Referenzprüfung bleibt erhalten | Reale Feuer-Originale, 4K/HEVC/HDR, keine neue Farbengine |
| Übrige IDs | Keine Statusänderung | Bisherige Kriterien unverändert |

32 gezielte Prüfungen (7 Altfehler-Reproduktionen, 25 Schutz-/Integrationsprüfungen), 206 ausgewählte Regressionen (172 ältere, 18 V22.46, 16 V22.47), 89 Inline-Syntaxprüfungen, 2 unabhängige Medienprüfungen bestanden. Kein neuer nativer Browser- oder Geräteexport, kein gemessener RAM-Verbrauch. Eine zusätzliche historische Farb-QC-Suite mit Nutzer-Originalexporten wurde nicht abgeschlossen; siehe Testbericht. Keine produktive Cloud-/Website-/DB-Aktion.

---

# Phoenix Flames Editor – Master-Checkliste V22.47

Export Quality & Frame Integrity · 10.12.2026. Vollständige Fortführung V22.46; bisherige Master-Datei folgt bytegetreu. Alle 78 Aufgaben und 38 Praxisbefunde erhalten. Status unverändert: 21 erledigt, 55 teilweise, 2 offen. 57 verbleibend, 26,9 % abgeschlossen.

| Bezug | V22.47 Teilfortschritt | Offen |
|---|---|---|
| 73 / PT-02 | Indexlücken und Quellenwechsel während Quellbildprüfung abgewiesen; unabhängiger Referenzvergleich erkennt 25/29 eingefrorene bewegte Paare | Echter Geräteexport, Ruckelursache |
| PT-03 | Referenzvergleich RGB-Abweichung; falsche Range reproduziert | Neue Original-/Exportvergleiche, HDR/HEVC; keine Farbengine-Änderung |
| PT-01/04/05/07/37 | AAC-Konfigurations- und Zeitstempelschutz; 80 ms progressive Drift erkannt | Reale native Encoder und A/V-Sync, 4K |
| 71/74 | 18 Recovery-Regressionen bestanden | Reale IDB, Neustart, Quote, Mehrtab; kein finaler MP4-Resume |
| Übrige IDs | Keine Statusänderung | Bisherige Kriterien |

16 gezielte Prüfungen (4 Reproduktionen mit V22.46, 12 Schutz-/Integrationsprüfungen), 190 Regressionen, 89 Syntaxprüfungen, 6 unabhängige Bild-/Farbprüfungen, 8 A/V-Fixtures (6 wiederholt, 2 neu). Alle bestanden. Keine echte neue Editor-Exportdatei, keine Browser-/Geräteabnahme, keine produktiven Änderungen.

---

# Phoenix Flames Editor – Master-Checkliste V22.46

**Render Recovery & Final Acceptance · 10.12.2026**

Verbindliche Fortführung V22.45. Historisches Dokument folgt vollständig bytegetreu. Keine neue Master-ID; keine Hochstufung ohne praktische Abschlussnachweise. Keine produktive Cloud-, Website- oder DB-Änderung.

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

26,9 % historischer Master-Fortschritt; 57 verbleibende Master-Aufgaben; alle 38 Praxis-IDs einschließlich aller P0 bleiben erhalten.

| ID | Teilfortschritt V22.46 | Verbleibender Nachweis |
|---|---|---|
| 71 | Reproduzierte Vermischung von Sitzungs-/dauerhaftem Spool verhindert; verifizierten Spool exklusiv übernehmen; Abbruch-/CAS-/Schreibschutz; Budget nach Resume korrekt initialisiert | Echter Browserneustart, Quote, Mehrtab, End-to-End-Render |
| 74 | Kanonische Segmentgrenzen, erneute Revisionsprüfung nach Restore, Schreibtransaktion mit Guard; echte VP8-Pakete byteidentisch nach simuliertem Neustart | Echte IDB-Transaktionen und Neustart, Quoten-/Fehlerszenarien |
| 73 / PT-02 | Frame-Index-/Callback-/Renderregressionen erneut bestanden, kein neuer finaler Renderer | Originalbildvergleich und tatsächlicher neuer Präzisions-Export |
| PT-01/03/04/05/07/37 | Bestehende Render-/Audit-/Mix-Funktionen erneut teilgeprüft; keine Aussage über neue Exportqualität | G2/G3/G8, echte Geräteexporte und Originalmaterial |
| PT-30/31/32 | Recovery-/Team-Regressionsprüfung (Testdoubles) bestanden; keine Hostingänderung | Echter Android-Zugriff, lokale Sicherung und isolierte Team-Abnahme |
| Übrige IDs | Keine neue Statusänderung, alle Kriterien aus V22.45 erhalten | Siehe bisherige Generalprobe und Master |

Nachweise: 18 neue + 172 Regressionen = 190 Node-Teilprüfungen, 89 Syntaxprüfungen, 12 unabhängige Audit/A-V-Fixture-Prüfungen separat. 8 echte VP8-Pakete byteidentisch rekonstruiert, FFmpeg framemd5 identisch. Browsernavigation weiterhin administrativ blockiert. Keine praktische Freigabe. Checkpoint-Schutz gilt für Offline-Proxys, nicht finale Export-Wiederaufnahme.

---

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.45 – Stability & Presentation · 10.12.2026**

Verbindliche Fortführung V22.44; das vollständige bisherige Dokument folgt unten bytegetreu. Keine neue Master-ID, keine Status-Hochstufung, keine produktive Cloud-/Website-/Datenbankänderung. V22.45 ist ein Kandidat für die praktische Generalprobe, keine Produktionsfreigabe.

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

26,9 % historischer Master-Fortschritt; 57 verbleibende Master-Aufgaben, alle 38 Praxis-IDs erhalten. 20 Praxis-P0 einzeln abgeglichen:

| ID | Aufgabe | V22.45-Nachweis / Teilstand | Verbleibender Nachweis |
|---|---|---|---|
| PT-01 | Ruckeln im normalen Full-HD-Export | Teilfortschritt: externe dekodierte Frame-Analyse alter Exporte | Neuer Normalexport und Originalvergleich; Normalrenderer unverändert |
| PT-02 | Bildwiederholungen im MP4-Präzisionsexport | Code: PTS-Lücken nicht als gültige Frames werten; nach 3 aufeinanderfolgenden fehlenden Callback-Bestätigungen bei indexierter Quelle und vorhandener Callback-API abbrechen | Neue reale Exportdatei, Quellframes und Bewegung vergleichen; mögliche Abbrüche am Gerät |
| PT-03 | Farbveränderung beim Präzisionsexport | Farb-QC und realer synthetischer Mux erneut geprüft; fehlende Tags alter Präzisionsdatei reproduziert | Original-Farbtreue, HDR/HEVC und neue Exporte |
| PT-04 | Qualitätskontrolle erkennt Inhaltsfehler nicht zuverlässig | Neuer unabhängiger Decoder-Audit mit 6 Prüfungen, alten Exporten und synthetischer Bewegung/Repeat-Negativkontrolle | Quell-/Vorschau-/Exportreferenz, echte Bildinhalte; keine automatische Freigabe |
| PT-05 | Tatsächliche Bild-Ton-Synchronität und Spur-Mix | 6 A/V-Referenzfälle erneut richtig erkannt; Audioabdeckung alter Exporte gemessen; Offline-Mix-Regressionsprüfungen | Tatsächlicher V22.45-Referenzexport Anfang/Mitte/Ende und Spur-Mix |
| PT-07 | 4K-Export, früherer Audioversatz und HEVC | Unverändert offen; keine 4K-Ausgabe oder HEVC-Render neu geprüft | 4K/HEVC und Sync am Gerät, PT-06 |
| PT-08 | Schnittbefehle wirken auf falsche Auswahl | 27 Auswahl-/History-Regressionsprüfungen und 24 Visual-Prüfungen erneut bestanden | Echte Befehlszuordnung aller Spuren |
| PT-09 | Audioclip teilen | Audio-Split-Regression bestanden | Tatsächlicher Split, Fades/Keyframes |
| PT-10 | Audioclip duplizieren | Duplikat-Regressionsprüfung bestanden | Geräteabnahme |
| PT-11 | Audioclip löschen und mehrere Audioclips separat bearbeiten | Lösch- und History-Regression bestanden | Geräteabnahme ohne andere Spuren |
| PT-12 | Eindeutige visuelle Auswahl, Mehrfachauswahl und Verknüpfungen | Auswahlkern bytegleich; keine neue Mehrfachauswahl | Link/Unlink und Mehrfachauswahl offen |
| PT-13 | Mobiles Verschieben von A2/A3 | Touch-/Audio-Regressionsprüfungen bestanden | Echte mobile Verschiebegeste |
| PT-14 | Kontinuierliches Randscrollen am Handy | Randscroll-Regressionsprüfung bestanden | Echter Finger am Rand |
| PT-15 | Nullpunkt, Kollision und Magnetfunktion auf Mobilgeräten | Kollisions-/Trim-Regression bestanden | Magnet/Nullpunkt/Spurgrenze auf Handy |
| PT-21 | Individuelle Farbkorrektur statt globaler Anwendung | 17 Clip-/Audit-Regressionen bestanden | Individuelle Farbwerte in echten Vorschauen/Exporten |
| PT-26 | Overlay-Clip-Einstellungen öffnen | 24 Visual-/Inspector-Regressionen bestanden | Echter mobiler Inspector-Aufruf |
| PT-30 | Android: Editor nach Schließen nicht dauerhaft wieder erreichbar | Keine Hosting- oder Android-Zugriffsänderung | Datei erneut lokal öffnen; dauerhaftes HTTPS nach Freigabe |
| PT-31 | Automatische lokale Wiederherstellung | Code: lokale Sicherung bei extern geänderter Basis pausiert; explizite Übernahme und Archiv; Team-Restore schützt auch Marker-/Schnittdaten ohne Medien | Neustart/Medienzuordnung/Mehrtab; localStorage nicht atomar; keine automatische Medienwiederherstellung |
| PT-36 | Rückgängig/Wiederholen für korrigierte Schnittbefehle | 27 Auswahl-/History- und 17 Clip-Tests erneut bestanden | Reale Undo/Redo-Prüfung aller betroffenen Spuren |
| PT-37 | Exportwarnung und vollständige Projekt-/Fassungszuordnung | Bestehende Exportpfade und Berichte erhalten; neue Exportwarnung bei fehlenden Frame-Bestätigungen | Echte Exportwarnungen, lokale/cloud Versionszuordnung; keine Produktionsschreibvorgänge |

PT-06/16–20/22–25/27–29/32–35/38: vorhandene Funktionen und Kriterien bleiben erhalten; keine neuen Gerätebefunde. PT-35 Layoutskript bytegleich, 13 Layout-Regressionsprüfungen. PT-32: zusätzliche Schutzregel beim Team-Öffnen; echte Konflikt-/Revisionsabnahme offen. PT-16–19: 15 Audio-/Trim- und 6 Projekt-/Mix-Regressionsprüfungen, keine neue Audio-Engine. PT-24–28: 24 Visual-Regressionen. Übrige IDs nicht neu implementiert.

Master-P0-Blocker aus V22.36: A 6/27/29/30/31/32/33/34/43/59; B 12/13/15/17/37/38/65/73; C 20/22/25/26/57/64/66/71/74; D 41/42/48/55/56/58/78; E 75/76. Alle 36 bleiben im bisherigen Block; zusätzlich die in V22.40 wiedereröffneten 8/9/44 wegen Praxisbefunden im Generalproben-Fokus (39 Prioritätsprüfpunkte, nicht 39 neue Aufgaben). A: Geräte/Orientierung; B: echter Export und Quelle; C: Wiederherstellung/CI/Checkpoint; D: freigegebene isolierte Testkonten; E: Hören/Export realer Musik. Kein einzelner Teiltest schließt automatisch alle zugehörigen Aufgaben. Die Abnahmekriterien stehen im unveränderten historischen Dokument.

Nachweise: 15 neue + 163 wiederholte Node-Teilprüfungen = 178/178; zusätzlich 6 unabhängige Bild-/Audioabdeckungstests und 6 A/V-Fixture-Ergebnisse (12/12), 89/89 Inline-Syntax separat. Synthetischer H.264-Mux 12 Frames mit FFmpeg erfolgreich dekodiert. Keine praktische V22.45-Geräte-/Cloud-/Exportabnahme; Browsernavigation administrativ blockiert. Details im Testbericht und in der Generalprobe.

Nächster Schritt V22.46: tatsächliche lokale Abnahme (G1–G6), weitere Fehlerbehebung nur auf reproduzierbarem Nachweis; alle P0 offen halten bis Abschlusskriterien erfüllt.

---

## Vollständiger unveränderter V22.44-Stand

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.44 – Visual Editing & Mobile Workflow · 10.12.2026**

Verbindliche Fortführung von V22.43. Der vollständige V22.43-Stand einschließlich aller historischen Master-Aufgaben, Abschlusskriterien und 38 Praxisbefunde wird unten bytegetreu angehängt. Keine produktive Website-/Cloud-/Datenbankänderung. Bestätigtes V22.39-Layoutskript unverändert.

## V22.44 – Aktueller Status

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

26,9 % Master-Fortschritt; 57 verbleibende Master-Aufgaben; 38/38 Praxis-IDs erhalten. Keine neue vollständige Freigabe.

| Praxis-ID | Stand V22.44 | Noch ausstehend |
|---|---|---|
| PT-24 | Teilumsetzung: T1-Text direkt im pausierten Hauptvorschaubild ziehen und über sichtbare DOM-Griffe skalieren. Vorhandene x/y/size-Felder, History vor/nach Commit, Cancel ohne Änderung, korrekte contain-Koordinaten und JSON-Validator geprüft. Kein Rahmen im Canvas. | Echte Handy-/PC-Gesten, Textrotation, Ausrichtung, tatsächliche Undo-/Redo-, Speicher- und Exportabnahme. |
| PT-25 | Teilumsetzung: Plus in Spurköpfen V1/V2/V3/T1/T2/A2/A3/A4, vorhandene Medien, lokaler Import, Abspielkopf/Projektanfang (V1 am Ende); T1/T2 direkt erstellen. A1 gekoppelt; klassisches A2 nicht automatisch umgewandelt. DOM-Testdouble für V2/A3/T1/T2. | Echte UI-/Touch-Abnahme, Import mit realen Medien, Sperren, Clipgrenzen und Timing. |
| PT-26 | Teilumsetzung: direkter, ID-gebundener Aufruf des ursprünglichen Mehrspur-Inspectors, Tab-/Panelwechsel und scrollIntoView nach RAF. Veraltete Auswahl wird verworfen. Inspector-Brücke in Testdouble geprüft. | Echter mobiler Tabwechsel und Scrollposition; keine Gerätebestätigung der Fehlerbehebung. |
| PT-27 | Teilumsetzung: direkte V2/V3-Positionierung, Skalierung und Drehung in pausierter bearbeiteter Hauptvorschau; vorhandene Datenfelder, Seitenverhältnis und Sperren berücksichtigt. Keyframes bewusst Inspector-only. Deckkraft/Effekte/Audio bleiben erhalten. | Tatsächliche Overlay-Wiedergabe, Pixel-/Exportprüfung, Deckkraft, Keyframes, Aus-/Einblenden, große/außerhalb liegende Overlays. |
| PT-28 | Teilumsetzung: Dialog an Timeline-Raute mit hartem Schnitt und Schwarzblende in bestehenden Dauern; kein Schreiben bei unveränderter Auswahl, Abbruch oder stale Schnittgrenze. | Reale Vorschau-/Exportprüfung; echte Bildüberblendung separat offen. |
| PT-13/14/22/23/35 | Bestätigtes Layout und Audio-/Touch-Kerne unverändert. Direkter Inspector-Zugang und neue Touch-Gesten, vorhandene individuelle V1-Regler erhalten. Regressionen bestanden. | Mobiles Randscrollen, zuverlässige Verschiebung A2/A3/A4, praktische Zugänglichkeit und Layoutprüfung. |
| PT-01/02/04 | Teilumsetzung: Vergleich nahegleicher zusammengesetzter Renderbilder vor Encoding in beiden Präzisionspfaden, getrennt vom Quellbild-Audit. Fehlende Messung erkennbar. | Reale Ruckelfreiheit, finale codierte Bildinhalte, echte Referenzvergleiche und Normalexport. |
| PT-03/05 | Farb-QC, synthetischer MP4-Mux und Offline-Mix-Regressionen bestanden; keine grundlegend neue Farb-/Audio-Engine. | Tatsächliche Farbtreue/HDR/HEVC, Bild-Ton-Synchronität, Audioqualität. |
| PT-08–12, PT-15–19, PT-36 | Auswahl-/Audio-/Trim-/Crossfade-Kerne erhalten. ID- und History-Schutz bei neuen Transformationen, Inspector-Feldern und Übergängen. 139 historische Teilprüfungen erneut bestanden. | Geräteabnahme, Mehrfachauswahl, V1/A1-Trennung, Keyframe-Trim, A2-Altmigration. |
| Alle übrigen Praxisbefunde | Unverändert fortgeführt. | Bestehende Abnahmekriterien unverändert. |

**Testnachweise:** 24 neue + 139 wiederholte = 163/163 Teilprüfungen; 89/89 Inline-JS-Syntax separat; 1.000 neue Geometrievarianten als Unterfälle. FFmpeg-Decode synthetischer 12-Frame-Mux erfolgreich. Browsernavigation weiterhin `ERR_BLOCKED_BY_ADMINISTRATOR`; keine praktische Geräte-/Team-/Exportfreigabe. Details im Testbericht. Der Rahmen ändert sich während der Geste, die tatsächlichen Bildwerte erst beim Loslassen. Keine produktive Änderung.

**Nächster Schritt V22.45 – Stability & Presentation:** Priorität Export-/Bewegungs-/Farbqualität, stabile Projektwiederherstellung, sichere Auswahl- und Audioabnahme, Cloud-/Team-Prüfplan und praktische Generalprobe vor 13.12.2026. Kein Abschluss ohne Nachweis, kein produktiver Website-/Datenbank-Eingriff. Keine Absenkung der Kriterien.

---

## Vollständiger unveränderter V22.43-Stand

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.43 – Individual Clip Control · 10.12.2026**

Verbindliche Fortführung von V22.42. Alle 78 Master-Aufgaben, Abschlusskriterien und 38 Praxis-IDs bleiben im folgenden unveränderten historischen Original erhalten. Keine produktive Cloud-/Datenbank-/Website-Änderung. Das bestätigte Layoutskript `pf2239-toolbar` ist bytegleich.

## V22.43 – Aktueller Status

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

26,9 % Master-Fortschritt; 57 verbleibende Master-Aufgaben. 38/38 Praxis-IDs erhalten. Keine neue vollständige Freigabe. Code- und Testfortschritt ist nicht gleich Geräteabnahme.

| Praxis-ID | Stand V22.43 | Noch ausstehend |
|---|---|---|
| PT-21 | Teilumsetzung: optionales `clipGrade` am einzelnen V1-Clip mit Helligkeit (70–140 %), Kontrast (70–140 %), Sättigung (0–160 %), Farbton (−30–30°), Zoom (100–200 %) und Look (neutral/Schwarzweiß/Sepia). Gemeinsames `imageFrame` nutzt tatsächlich dargestellten `activeClip`, nicht Inspector-Auswahl; Filter und Zoom für Vergleichs-Original nicht zusätzlich angewendet. Alte Projekte ohne Feld behalten Neutralverhalten. JSON-Validierung, Snapshot/History, Reset, Split-/Duplikat-Vererbung mit unabhängigem anschließendem Ändern geprüft. | Tatsächliche Vorschau und Normal-/Präzisionsexporte auf PC und Handy; Pixelvergleich mit Originalen und kombinierten Projekt-Effekten/LUTs; Overlay-Farbkorrektur, weitere Effekte, vollständig unabhängige Effekt-/Bildeinstellungen. |
| PT-22 | Teilumsetzung: `Auswahl bearbeiten` ermittelt die eindeutige V1-ID, öffnet Werkzeuge, scrollt zum bestehenden Clip-Inspector. Individuelle Tempo- und Lautstärke-Regler bleiben erhalten, Änderungen nur bei gültiger V1-Auswahl; echte Produktions-Inspector-Funktionen im DOM-Testdouble geprüft. | Echter Touch-/Desktop-Test und Bild-/Tonprüfung; Auswahl nach Laden, Tastatur, Rotation, fehlenden Medien. |
| PT-23 | Teilumsetzung: Auswahl-Modus zeigt V1-Clipwerte; Projekt-Modus enthält die globalen Farb-, Tempo- und Reel-Effekt-Regler. Globaler Farbkopf und Details explizit beschriftet. Clip- und Projektfilter wirken kumulativ; bestehende globale Wärme, Vignette, Leuchteffekte und Übergänge bleiben im bisherigen Nachbearbeitungsschritt erhalten. Individueller Zoom ergänzt; bestehende Spiegelung und Motivfokus auf echte V1-Auswahl begrenzt. Fokus-Panel weist darauf hin, dass 9:16-Aktivierung/Format projektweit wirken. | Vollständige visuelle Abnahme, individuelle Drehung, weitergehende Effekte und Bildeinstellungen, direkter Vorschau-Transform, getrennte Wirkung von Projekt-/Clip-Werten; KI-Fokus weiterhin zurückgestellt. |
| PT-01/02/04 | Teilumsetzung: Quellbild-Audit zählt errechnete/aus Index abgeleitete PTS ohne beobachteten Video-Callback nicht mehr als beobachtete Bildpaare. Getrennte Statistik erwarteter und beobachteter Zeitstempel im Sinne der bestehenden Unknown-Pair-Messung; gezielte Negativkontrolle bestanden. Beide Präzisionspfade und Normalpfad nutzen gemeinsamen Zeichenpfad für neue Clipwerte. | Reale Bewegung, Frame-Inhaltsvergleich und Ruckelfreiheit weiterhin offen; Normalexport nicht neu entwickelt, keine neuen Nutzer-Exporte. |
| PT-03 | Teilumsetzung: gemeinsame Clipfilter vor bestehender projektweiter Nachbearbeitung, Farb-QC/MP4-Mux-Regressionen erneut bestanden. Kein Nachweis physischer oder visueller Farbtreue. | Echte Normal-/Präzisions-Exporte mit unverändertem Original, Farbmessung, Kamera-LUT/HDR/HEVC. |
| PT-05 | Keine neue Audio-Engine-Änderung; Offline-Mix-Zeitplan, A2/A3/A4 und Legacy-Loop erneut im Testdouble geprüft. | Echte Bild-Ton-Synchronität, Spur-Mix und Klang. |
| PT-08–12, PT-36 | Teilumsetzung: alter Hauptclip-Inspector kann bei Zusatzclip/Originalton/ungültiger Auswahl nicht mehr Tempo, Lautstärke, Spiegelung, Farbe oder Präzisionsbearbeitung auf V1 anwenden. Explizite Auswahl aktualisiert Werkzeuge, auch nach Programmsprüngen. 27 Selection-/History-Regressionen; neue Clip-Grade-Undo/Redo- und Split-/Duplikat-Tests. | Praktische Abnahme; echte Mehrfachauswahl, Link/Unlink V1/A1, sämtliche Schnittwerkzeuge auf geeigneten Spuren. |
| PT-13–19 | V22.42-Audiokern und Crossfade-Kern bytegleich erhalten; Audio-, Trim-, Touch-, Kollisions- und Mischprüfungen erneut bestanden. | Unveränderte Geräteabnahmekriterien, insbesondere Touch-Verschieben, Keyframe-Trim, Crossfade und A2-Altprojekt-Migration. |
| PT-35 | Layoutskript bytegleich; 13 Toolbar-Regressionen bestanden; bestätigte Position von Vorschau und Timeline-Werkzeugen beibehalten. | Neue Werkzeugansicht im tatsächlichen Handy-/Desktopbrowser. |
| PT-06/07, PT-20, PT-24–34, PT-37/38 | Unverändert fortgeführt. | Bestehende Abnahmekriterien unverändert. |

**Testnachweise:** 17 neue gezielte Teilprüfungen, 122 wiederholte Teilprüfungen, insgesamt 139/139. 86/86 Inline-JS-Syntax separat. 239 bestehende statische Nicht-Script-IDs erhalten, 1 neue Style-ID; keine neuen ID-Duplikate. Echter synthetischer MP4-Mux mit 12 Frames unabhängig FFmpeg-dekodiert; Browsernavigation erneut `ERR_BLOCKED_BY_ADMINISTRATOR`. Keine echte Geräte-/Cloud-/Exportabnahme, keine neue Freigabe.

**Nächster Schritt V22.44 – Visual Editing & Mobile Workflow:** PT-24 bis PT-28, PT-13/14/22/23/35 und offene P0-Export-/Schnitt-/Audioaufgaben weiterführen. Direkte Text-/Overlay-Transformation, Spur-Plus, zuverlässiger Inspector-Zugang; keine KI-Ausweitung vor sicherer Grundfunktion. Präsentation am 13.12.2026, Website-Integration erst danach.

---

## Historischer Stand V22.42 (unverändertes Original)

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.42 – Audio Editing & Track Control · 10.12.2026**

Verbindliche Fortführung von V22.41. Alle 78 Master-Aufgaben, Abschlusskriterien und 38 Praxis-IDs bleiben unverändert im historischen Originalabschnitt erhalten. Keine produktive Cloud-/Datenbank-/Website-Änderung. Das bestätigte Layoutskript ist bytegleich.

## V22.42 – Aktueller Status

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

Keine neue vollständige Freigabe. 26,9 % Master-Fortschritt; 57 verbleibende Master-Aufgaben. 38/38 Praxis-IDs erhalten. Code- und Testfortschritt ist nicht gleich Geräteabnahme.

| Praxis-ID | Stand V22.42 | Noch ausstehend |
|---|---|---|
| PT-13 | Teilumsetzung: A2/A3/A4 teilen sich dieselbe Clip-Engine; Langdruck-Kontextmenü im Verschiebemodus nicht armiert; laufendes Drag verhindert natives HTML-Drag; aktuelle, sichtbare, nicht gesperrte Clip-ID geprüft. | Echter Touch-Test auf Handy; A2/A3/A4 einzeln. |
| PT-14 | Teilumsetzung: bestehender RAF-Randscroll für Verschieben und jetzt auch Trim-Griffe genutzt; festgehaltener Finger und Cancel im Pointer-Testdouble erfolgreich. | Browser-/Geräteabnahme; Scrollen vs. Verschieben, Zoom, Stop. |
| PT-15 | Teilumsetzung: A2 nutzt vorhandenen Platzierungsplan; 0-Grenze, Projektgrenze, Kollisionsschutz und Magnet/Snap beim Verschieben erhalten; Trim nutzt vorhandenes Snap/Frame-Raster, feste Clipnachbarn. | Echtes Magnet-/Kollisionsverhalten am Handy; PC-Nachtest für A2 und Griffe. |
| PT-16 | Teilumsetzung: goldene linke/rechte Trim-Griffe für ausgewählte A2/A3/A4-Clips im Scrollmodus; Maus/Touch und Randscroll, linke Kante hält Quell-Timeline-Zuordnung und rechte Kante fest; min. 100 ms, Quelle/Projekt/Nachbargrenze, proportional begrenzte Fade-Dauern, History. 1.200 deterministische Trim-Fälle. | Reale Wellenform-/Wiedergabe-/History-Abnahme; Keyframe-Trimming, überlappende Altclips und über Projektende reichende Altclips nicht automatisch geändert; Crossfade nach Trim erneut prüfen. |
| PT-17 | Teilumsetzung: neue A2-Musikclips sind normale Mehrspurclips mit Position, Trim, Split, Duplicate, Remove und Mixer. Alte Projekte mit klassischer Hintergrundmusik bleiben unverändert; explizite Loop/Beat-Option erhalten. A2-Modi dürfen nicht gleichzeitig existieren; Projektvalidator, Import und History schützen davor. Kein stiller Datenverlust, keine automatische Migration. | Alte Musikprojekte auf echter UI öffnen, neue speichern/neu öffnen; automatische/meldungsgeführte verlustfreie Migration inkl. Loop/Beat, Legacy-Musik undo und Rückwärtskompatibilität neuer A2-Projekte zu älteren Editoren offen. |
| PT-18 | Teilumsetzung: A2/A3/A4 verwenden denselben Start-Selektor (00:00 oder Abspielkopf) und Belegungszählung; separate Loop/Beat-Schaltfläche und Modushinweis. | Mehrfachbelegung und Startwahl am Gerät bestätigen. |
| PT-19 | Teilumsetzung: A2-Clip verwendet vorhandene Wellenform, Bus, Mute/Solo/Pan/EQ/Fades; Crossfade-Plan unterstützt zwei verschiedene A2–A4-Clipspuren und verweigert dritte überlappende Clipspur. Offline-Mix-Plan im Web-Audio-Testdouble geprüft; zu kurze dekodierte Zusatzquelle >20 ms Abweichung verweigert Export statt still zu verkürzen. | Echte Audioausgabe, Wellenform nach Trim, Crossfade und Knackfreiheit; A/V-Synchronität, Audio-/Pegelvergleich; klassische Musik ist kein Clip-Crossfade-Partner. |
| PT-08–11 | Teilumsetzung fortgeführt: A2-Clipbefehle nutzen denselben V22.41-Dispatcher, keine implizite Mutation anderer Spuren; je A2-Split/Duplicate/Remove und Undo/Redo geprüft. | Praktische Abnahme PC und Handy; keine Master-Aufgabe geschlossen. |
| PT-12 | V1/A1 unverändert gekoppelt. Eine eindeutige aktive Clip-ID; Sperren weiter vorhanden. | Echte Mehrfachauswahl und Link/Unlink nicht umgesetzt. |
| PT-36 | Teilumsetzung: bestehende 23 Selection-/History-Prüfungen plus drei A2-Operationen mit Undo/Redo, ein gemischter A2-Modus-History-Schutz. Direkter Trim als Vorher/Nachher-Transaktion getestet. | Reale Undo/Redo-/Restore-Abnahme, insbesondere nach Trim und Wechsel Legacy-Modus. |
| PT-01/02/04 | Teilumsetzung: zusätzliche benachbarte Quellbildpaare unabhängig von gesicherten PTS zählen; nahegleiche Bilder und Paare ohne PTS-Nachweis getrennt ausweisen. Keine Ruckelfreiheit behauptet; zugelassene Wiederholungen und Standbilder möglich. | Originalclips und neue Render beider Pfade unabhängig vergleichen; Normalexport verbessern, vollständige Inhaltsprüfung. |
| PT-03 | V22.41-Farbmetadatenprüfung unverändert; 6 Farb-QC- und 26 Render-Regressionen erneut bestanden. | Neue echte Exporte und Original-Farbvergleich, nicht nur Metadaten. |
| PT-05 | Offline-Mix-Zeitplan für A2/A3 und Legacy-Loop im Testdouble geprüft; kein A/V-Beweis. | Reale Audio-/Videodateien, Spur-Mix und Bild-Ton-Synchronität. |
| PT-35 | Layoutskript bytegleich; 13 Toolbar-Regressionen bestanden. | Praktische Handyabnahme der neuen Griffe; bestätigte Anordnung bleibt. |
| PT-06/07, PT-20–34, PT-37/38 | Unverändert fortgeführt. | Bestehende Abnahmekriterien unverändert. |

**Testnachweise:** 27 neue gezielte Teilprüfungen (15 Audio-/Trim-/Quellbild-/Kontextlogik, 6 Projekt-/Offline-Mix, 4 zusätzliche Selection-/History-Tests, 2 zusätzliche Pointer-Tests); 95 wiederholte Teilprüfungen (26 Render, 6 Farb-QC, 23 Touch/Placement, 4 Audio-Library, 23 Auswahl/History, 13 Layout). 122/122 insgesamt, inklusive 1.200 neuer Trim- und 1.500 wiederholter Platzierungsvarianten als Unterfälle. 85/85 Inline-Syntax. Testdoubles sind keine Browser-, Audio- oder Cloud-Abnahme. Browsernavigation weiterhin `ERR_BLOCKED_BY_ADMINISTRATOR`. Keine neue reale Ausgabe. Unveränderte V22.41 als Rückfallversion.

**Nächster Schritt V22.43 – Individual Clip Control:** Individuelle Farbkorrektur, Clip-Tempo am Handy und klare Clip-/Projektebene gemäß Praxisregister unten priorisieren. PT-01–05 und offene Audio-/Auswahl-Aufgaben parallel. Keine künstliche Schließung ohne Nachweis. Website-Integration erst nach Präsentation am 13.12.2026.

---

## Historischer Stand V22.41 (unverändertes Original)

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.41 – Timeline & Selection Integrity · 10.12.2026**

Verbindliche Fortführung von V22.40. Alle 78 Master-Aufgaben, Abschlusskriterien und 38 Praxis-IDs bleiben erhalten; die historischen Abschnitte darunter sind unveränderte Momentaufnahmen. Keine produktive Cloud-/Datenbank-/Website-Änderung.

## V22.41 – Aktueller Status

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 21 | 21 | 0 |
| Teilweise | 55 | 55 | 0 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

Keine neue vollständige Freigabe. 26,9 % historischer Master-Fortschritt; 57 verbleibend. Neue Codeumsetzung und Teilprüfungen sind kein Ersatz für die Geräteabnahme.

| Praxis-ID | Stand V22.41 |
|---|---|
| PT-08 | Teilumsetzung: zentrale aktive Clip-ID und Typ/Spur, kein V1-Fallback bei fehlender, veralteter, verborgener oder ungeeigneter Auswahl; Toolbar, Kontextmenü, Tastatur und Inspector für die priorisierten Befehle angepasst. Reale UI-Abnahme offen. |
| PT-09 | Teilumsetzung: A3/A4-Split am Abspielkopf, Quell-In/Out, neue ID, äußere Fade-Kurven, kein Ripple auf andere Spuren. Mindestens 100 ms je Seite; Schnitte innerhalb laufender Blenden bzw. bei Keyframes werden abgelehnt statt Envelope zu verfälschen. Reale Wiedergabe/Export offen. |
| PT-10 | Teilumsetzung: Duplikat erhält eigene ID und tief kopierte Eigenschaften; A3/A4 nur bei kollisionsfreiem Platz. Bestehende Overlay-Duplikation bleibt möglich. Reale Geräteabnahme offen. |
| PT-11 | Teilumsetzung: Löschen exakt nach Clip-ID; mehrere A3/A4-Clips separat, keine implizite Mutation von V1/A1/A2. Grenzen im Testdouble nachgewiesen; reale UI-/Audioabnahme offen. |
| PT-12 | Teilumsetzung: eine visuell markierte aktive Auswahl; Spur-/Zielanzeige, versteckte/gesperrte/fehlende Ziele gesperrt. V1/A1 bleiben gekoppelt (A1 nicht separat strukturell bearbeitbar); A2 weiterhin Projektmusik. Modifikator-Klick signalisiert noch nicht verfügbare Mehrfachauswahl; kein Gruppenedit oder Link/Unlink umgesetzt. |
| PT-36 | Teilumsetzung: produktiver Snapshot-/Restore-Code und Zusatzspur-Normalisierung im VM-Testdouble für Split, Duplicate, Remove geprüft. Undo/Redo setzt Auswahl bewusst zurück; Medien/UI simuliert. Echte Wiederherstellung und weitere Spuren offen. |
| PT-01/02 | Weiter offen: Quellbild-Audit nur bei endlichen PTS; V22.40-Renderlogik und 26 Regressionen erhalten. Keine neue Ausgabe am Gerät und kein Nachweis flüssiger Bewegung. |
| PT-03/04 | Teilumsetzung: fertigen MP4-Container direkt auf nclx auslesen; Abgleich der vier Felder mit tatsächlicher Encoder-/SPS-Metadatenmeldung, fehlende/widersprüchliche Angaben als Warnung. Keine Aussage über Farbtreue zum Original. Zwei reale V22.39-Ausgaben und synthetischer Mux geprüft. |
| PT-35 | Erhalten: V22.39-Layoutskript bytegleich, 13 gezielte Toolbar-Regressionen. Praktische V22.41-Handyabnahme offen. |
| PT-05–07, PT-13–34, PT-37–38 | Unverändert fortgeführt, keine neue Geräteabnahme. |

**Testnachweise:** 23 neue Selection-/History-Prüfungen, 6 neue Farb-QC-Prüfungen (davon zwei mit realen alten Nutzerausgaben), 66 wiederholte Teilprüfungen (4 Audio-Library, 23 mobile/Touch inkl. 1.500 Platzierungsfälle, 13 Toolbar, 26 Render), 84/84 Inline-JavaScript-Syntax. Browsernavigation weiterhin `ERR_BLOCKED_BY_ADMINISTRATOR`. Keine echte V22.41-Geräte-, Cloud- oder Exportfreigabe. V22.40 und V22.39 bleiben unverändert.

**Nächster Schritt V22.42:** Audio Editing (PT-13–19 sowie noch offene PT-09–12/36). Einheitliche A2-Bearbeitung, direktes Kürzen und zuverlässige mobile Clip-Gesten, Spur-Lock/Collisions/Fades, Undo/Redo. Weiter parallel Render-/Farbqualität PT-01–05. Präsentation am 13.12.2026, Website-Integration erst danach.

## Historischer Stand V22.40 (unverändert, nicht aktueller Status)

# Phoenix Flames Editor – Master-Checkliste mit Praxisabgleich

**V22.40 – Render & Motion Quality · 10.12.2026**

Verbindliche Fortführung des Praxisabgleichs V22.39. Die folgende ursprüngliche Praxisrevision ist als Historie erhalten; neue Umsetzung und Status siehe V22.40-Block. Grundlage: gemeinsame Handy- und PC-Tests vom 09.–10.12.2026 einschließlich der im Gespräch berichteten Exportanalysen. Keine neue Codeversion, kein neuer Testlauf, keine produktive Änderung. Die im Gespräch berichteten Messwerte sind hier als historische Befunde übernommen; nicht in dieser Dokumentationsrevision neu gemessen. Keine Behauptung, dass noch nicht getestete Funktionen fehlerhaft oder freigegeben sind.

## V22.40 – Umsetzung und Status (aktuell)

| Status | Beginn | Ende | Änderung |
|---|---:|---:|---:|
| Erledigt | 24 | 21 | −3 |
| Teilweise | 52 | 55 | +3 |
| Offen | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |

Keine neue Master-ID; 38 Praxis-IDs bleiben als Unteranforderungen separat erhalten. Keine neue vollständige Freigabe. 8, 9 und 44 wiedereröffnet (siehe einzelne Aufgaben); 7 bleibt im historischen manuell bestätigten Umfang, automatisches Öffnen weiterhin unter PT-31/ID 20; 69 bleibt im ausdrücklich definierten Metadatenanalyse-Umfang, Farbtreue des Exports ist NICHT abgeschlossen. 21 erledigt / 57 verbleibend, 26,9 % historischer Master-Fortschritt. Die alten Status- und Abschlussberichte im weiteren Dokument sind historische Momentaufnahmen.

| Praxis-ID | Stand V22.40 |
|---|---|
| PT-01 | Weiterhin offen: variable Container-Zeitintervalle werden nun ausdrücklich gewarnt; Echtzeit-Renderpfad nicht neu entwickelt, Bewegung nicht verbessert nachgewiesen. |
| PT-02 | Teilumsetzung: mittige Zielraster-Abtastung und Quellframe-Mittelpunkt; validierte Präsentationsindizes, B-Frames mit eindeutiger voller Einzeleditliste, requestVideoFrameCallback vor Seek, kontrollierte Wiederverwendung und Abbruch bei widersprüchlichem Zeitstempel. Fehlende Callback-Unterstützung bleibt als unbestätigt sichtbar. |
| PT-03 | Teilumsetzung: Encoderfarbwerte und SPS-Farbangaben zusammenführen, bekannte vollständige Werte als MP4 nclx ausgeben, Konflikte ablehnen, Unbekanntes nicht raten. Kein Nachweis der Original-Farbtreue. |
| PT-04 | Teilumsetzung: Quellbild-Audit während beider Präzisionsrenderpfade, Warnung bei nahezu identischen Quellbildern mit wechselndem Zeitstempel und bei fehlendem Index/Callback; exakte Export-URL-Zuordnung. Noch keine vollständige Prüfung dekodierter Ausgabebilder gegen Quellreferenz. |
| PT-05–38 | Unverändert weitergeführt; keine neuen Gerätebefunde. PT-35 Layoutcode bytegleich erhalten; 40 gezielte Regressionen bestanden. |

Berührte Masterbereiche: 8, 9, 12, 17, 26, 38, 44, 60, 61, 69, 73; kein pauschaler paralleler Abschluss. 26 neue Teilprüfungen, 40 wiederholte Teilprüfungen, 83/83 JavaScript-Syntax; unabhängige FFmpeg-Dekodierung der synthetischen neu gemuxten 12-Frame-MP4. Browsernavigation weiterhin ERR_BLOCKED_BY_ADMINISTRATOR. Keine echte V22.40-Exportabnahme, keine produktive Cloud-/Website-Änderung. V22.39 bleibt unverändert.

Nächster Schritt V22.41: Timeline & Selection Integrity (PT-08–12, 36). Kritische Exportpunkte PT-01–04 bleiben parallel offen. Bei nächster echter Renderabnahme Originale und beide neuen Ausgaben vergleichen; keine künstliche Fortschrittssteigerung.

## Statusführung (historischer Praxisabgleich V22.39)

Die 78 historischen Master-IDs und ihre bisherigen Abschlusskriterien bleiben unverändert (24 erledigt, 52 teilweise, 2 offen laut Basis). Diese Zahlen sind historische Aufgabenstatus, keine Gesamtfreigabe. Neue Praxis-IDs sind einzeln nachverfolgte Unteranforderungen bzw. Prüfungen, **nicht** zusätzlich gezählte Master-Aufgaben. Alte Teilabschlüsse sind keine Freigabe für neu gemeldete Fehler; insbesondere IDs 7/8/9/44/69 auf Geltungsbereich und ggf. Wiedereröffnung prüfen. Keine künstliche Statusänderung ohne Kriterienabgleich. P0/P1/P2 sind vorgeschlagene Prioritäten, nicht neue verbindliche Fristen.

Praxisregister: **38 Punkte** (13 Fehler, 9 Wünsche, 15 offene Prüfungen, 1 bestätigte Layout-Vorgabe); 20 P0, 16 P1, 2 P2.

## Praxisregister

### PT-01 · Ruckeln im normalen Full-HD-Export

- **P0 · Fehler**
- Befund: PC: Nutzer bewertet exportierte Videos als zu abgehackt; vorherige Analyse meldete variable Bildabstände.
- Abnahme: Gleichmäßige Bewegung gegen beide Originalclips prüfen; normale Ausgabe visuell und anhand Frame-Inhalten abnehmen.
- Bezug zu Master-IDs: 12, 17, 26, 38, 61, 73.

### PT-02 · Bildwiederholungen im MP4-Präzisionsexport

- **P0 · Fehler**
- Befund: PC: Ruckeln trotz 30-FPS-Raster; vorherige Analyse meldete 229/370 nahezu unveränderte Bildpaare im ersten Clip. Kein Originalvergleich vorhanden.
- Abnahme: Quellframe-Zuordnung je Zielzeitpunkt und tatsächliche Bewegung überprüfen; unbeabsichtigte Duplikate von legitimen Standbildern trennen.
- Bezug zu Master-IDs: 9, 17, 26, 61, 73.

### PT-03 · Farbveränderung beim Präzisionsexport

- **P0 · Fehler**
- Befund: PC: Nutzer bemerkt Farbänderung besonders im zweiten Clip; vorherige Analyse meldete fehlende Farbsignalisierung und dunklere Stichproben. Ursache offen.
- Abnahme: Original, Vorschau und beide Exporte mit korrektem Farbraum, Transferfunktion, Range und Primärwerten vergleichen.
- Bezug zu Master-IDs: 17, 26, 60, 69.

### PT-04 · Qualitätskontrolle erkennt Inhaltsfehler nicht zuverlässig

- **P0 · Offene Prüfung**
- Befund: Beide MP4-Exporte technisch akzeptiert, Nutzer beanstandet dennoch Ruckeln/Farben.
- Abnahme: Inhaltsprüfung mit Quellreferenz, Bewegungs- und Frame-Zuordnung, Farbdifferenzen; Warnungen nicht mit Freigabe gleichsetzen.
- Bezug zu Master-IDs: 26, 68, 69, 73.

### PT-05 · Tatsächliche Bild-Ton-Synchronität und Spur-Mix

- **P0 · Offene Prüfung**
- Befund: Spurlängen, Audiodekodierung und Audio-zu-Audio-Vergleich sind kein A/V-Nachweis.
- Abnahme: Unabhängige A/V-Ereignisprüfung am Anfang, in der Mitte und am Ende; Zusatzspuren und Übergänge mit Referenz prüfen.
- Bezug zu Master-IDs: 10, 17, 65, 66, 75.

### PT-06 · 4K-Ausgabevorlage und manuelle Ausgabeparameter

- **P1 · Wunsch**
- Befund: PC: Dropdown enthält Reel/Story 1080p, Feed, Aftermovie und 720p, keine explizite 4K-Vorlage.
- Abnahme: 4K-Ausgabe sichtbar wählbar, Encodergrenzen transparent; 4K 9:16/16:9, Bildrate, Qualität und Audio testen.
- Bezug zu Master-IDs: 12, 13, 17, 60, 64.

### PT-07 · 4K-Export, früherer Audioversatz und HEVC

- **P0 · Offene Prüfung**
- Befund: 4K-Praxistest zurückgestellt; keine aktuelle 4K-Freigabe.
- Abnahme: Echte 4K-Quellen inkl. HEVC/VFR und A/V-Referenz exportieren; Farben, Bewegung, Quellposition und Ton prüfen.
- Bezug zu Master-IDs: 17, 60, 61, 64, 65, 69, 73.

### PT-08 · Schnittbefehle wirken auf falsche Auswahl

- **P0 · Fehler**
- Befund: PC: A3 markiert, Teilen und Duplizieren bearbeiten V1/A1; Löschen wirkt zusätzlich auf A1/A2.
- Abnahme: Einheitliche aktive Clip-ID und Spur für Toolbar, Kontextmenü, Tastatur; keine implizite Bearbeitung fremder Spuren.
- Bezug zu Master-IDs: 8, 30, 31, 44.

### PT-09 · Audioclip teilen

- **P0 · Fehler**
- Befund: PC: A3 nicht teilbar; stattdessen V1/A1 betroffen.
- Abnahme: A3/A4 am Abspielkopf teilen, Grenzen/Quellzeit/Fades korrekt; V1/A1/A2 unverändert.
- Bezug zu Master-IDs: 8, 30, 75.

### PT-10 · Audioclip duplizieren

- **P0 · Fehler**
- Befund: PC: Duplizieren auf A3 kopiert V1/A1.
- Abnahme: Nur ausgewählten Audioclip duplizieren, eindeutige ID, kollisionsfreie Position; Original bleibt unverändert.
- Bezug zu Master-IDs: 8, 30.

### PT-11 · Audioclip löschen und mehrere Audioclips separat bearbeiten

- **P0 · Fehler**
- Befund: PC: erster A3-Löschvorgang löscht auch A1/A2; zweiter Audioclip nicht isoliert löschbar laut Nutzer.
- Abnahme: Einzelne A3/A4-Clips sicher löschen, alle nicht ausgewählten Spuren und Medienreferenzen bleiben unverändert. Undo/Redo exakt.
- Bezug zu Master-IDs: 8, 30, 44.

### PT-12 · Eindeutige visuelle Auswahl, Mehrfachauswahl und Verknüpfungen

- **P0 · Wunsch**
- Befund: Nutzerbefund falscher Zielclips; bewusste Mehrfachauswahl und V1/A1-Verknüpfung als Lösung vorgeschlagen.
- Abnahme: Aktive Auswahl klar sichtbar; Mehrfachauswahl und Link/Unlink explizit; gesperrte/verborgene Spuren und Tastenkürzel sicher behandeln.
- Bezug zu Master-IDs: 8, 30, 44.

### PT-13 · Mobiles Verschieben von A2/A3

- **P0 · Fehler**
- Befund: V22.39 Handy: Verschieben aktiv, beide Audioleisten unbeweglich. PC A3 nach Kürzung verschiebbar.
- Abnahme: Touch-Gesten auf realem Gerät für A3/A4; A2 entsprechend vereinheitlichter Bedienung; Position exakt und sichtbar übernehmen.
- Bezug zu Master-IDs: 6, 27, 30.

### PT-14 · Kontinuierliches Randscrollen am Handy

- **P0 · Offene Prüfung**
- Befund: Früher nur bei Fingerbewegung; V22.36 Hotfix simuliert, V22.39 praktisch nicht bestätigt, da Verschieben blockiert.
- Abnahme: Bei ruhendem Finger am Rand kontinuierlich horizontal scrollen, bei Loslassen stoppen; Zoom/Scroll-Modus korrekt.
- Bezug zu Master-IDs: 27, 30.

### PT-15 · Nullpunkt, Kollision und Magnetfunktion auf Mobilgeräten

- **P0 · Offene Prüfung**
- Befund: V22.32 Handy: über null und auf gleicher Spur überlappbar; V22.39 PC: beide Grenzen bestanden. Handy V22.39 nicht bestätigt.
- Abnahme: Auf Handy und PC Positionsgrenzen, Magnet-Snap und gleiche Spur prüfen; erlaubte Crossfades auf getrennten Spuren erhalten.
- Bezug zu Master-IDs: 8, 30, 75.

### PT-16 · Audioclips direkt an Rändern kürzen und verlängern

- **P1 · Wunsch**
- Befund: PC Kürzen via Inspector gelungen; direkter intuitiver Timeline-Weg nicht bestätigt.
- Abnahme: Trim-Griffe mit Maus und Touch, Quellgrenzen, Wellenform und Rückgängig prüfen.
- Bezug zu Master-IDs: 8, 30, 53.

### PT-17 · A2 als normaler Audioclip

- **P1 · Wunsch**
- Befund: PC: Musik nur über Musikbereich entfernt; gleichartige Timeline-Bearbeitung gewünscht.
- Abnahme: A2 auswählen, verschieben, trimmen, teilen, duplizieren, löschen; alte Musikprojekte migrieren, Loop/Beat-Funktionen erhalten.
- Bezug zu Master-IDs: 8, 30, 75, 76.

### PT-18 · Audioimport: Spurauswahl, Belegung und Startposition

- **P1 · Offene Prüfung**
- Befund: V22.32 A2 fehlte, A3/A4 visuell unklar, Einfügen am Playhead; V22.36 Korrekturen implementiert, vollständig nicht erneut abgenommen.
- Abnahme: A2/A3/A4 eindeutig auswählbar, Belegung sichtbar; Projektanfang als Standard und Playhead explizit; Mehrfachbelegung klar.
- Bezug zu Master-IDs: 27, 30, 31.

### PT-19 · Audio-Fades, Mixer, Crossfade und Wellenformen

- **P1 · Offene Prüfung**
- Befund: V22.32 Mixer und Fade-Grenze praktisch bestätigt; Crossfade zurückgestellt; V22.39 keine vollständige Wiederholungsprüfung.
- Abnahme: Mixer, Mute/Solo, Pan/EQ, Fades, Equal Power, Wellenform nach Edit und Export prüfen; Knacken ausschließen.
- Bezug zu Master-IDs: 10, 65, 75.

### PT-20 · Originalton nicht decodierbar / nicht vorhanden

- **P1 · Offene Prüfung**
- Befund: Handy-Screenshots A1 Warnung, PC bei anderem Material Wellenform sichtbar. Ursache je Quelle unklar.
- Abnahme: Mit Originalen unterscheiden: keine Spur, Codec nicht unterstützt, echter Decodefehler; korrekte Meldung und Export.
- Bezug zu Master-IDs: 10, 22, 60, 65, 68.

### PT-21 · Individuelle Farbkorrektur statt globaler Anwendung

- **P0 · Fehler**
- Befund: Handy und PC: ausgewählter Clip geändert, beide Clips farblich verändert.
- Abnahme: Clip-eigene Werte für Helligkeit, Kontrast, Sättigung, Filter, Effekte und globalen Modus getrennt; Vorschau, Export, Undo und Speicherung prüfen.
- Bezug zu Master-IDs: 8, 26, 31, 69.

### PT-22 · Individuelles Clip-Tempo mobil nicht zugänglich

- **P1 · Fehler**
- Befund: Handy globaler Effekt; PC Clip-Tempo und Clip-Lautstärke unabhängig bestanden.
- Abnahme: Mobil denselben individuellen Zugriff anbieten und klar vom globalen Modus unterscheiden; PC-Funktion erhalten.
- Bezug zu Master-IDs: 27, 30, 31.

### PT-23 · Clip- vs. Projekteinstellungen klar trennen

- **P1 · Wunsch**
- Befund: Auswahl bearbeiten führte zu globalen Reglern; Bildausschnitt/Effekte nicht individuell abgenommen.
- Abnahme: Explizite Geltungsbereichanzeige, individuelle Lautstärke/Tempo erhalten; Zoom, Ausschnitt, Drehung, Spiegelung und Effekte getrennt prüfen.
- Bezug zu Master-IDs: 8, 27, 31.

### PT-24 · Text direkt in Vorschau bewegen und skalieren

- **P1 · Wunsch**
- Befund: Handy: zeitliche Textanzeige bestanden, Nutzer wünscht Position und Größe direkt.
- Abnahme: Text ziehen, skalieren, ausrichten, ggf. drehen; Timing und Ergebnis im Export erhalten.
- Bezug zu Master-IDs: 27, 29, 31.

### PT-25 · Overlay und Medien direkt an der Spur hinzufügen

- **P1 · Wunsch**
- Befund: Handy: V2-Einfügen via Mehrspur-Inspector gelungen, aber sehr umständlich; fehlender offensichtlicher Hinzufügen-Button.
- Abnahme: Direktes Plus an geeigneten V2/V3/T1/T2/A-Spuren, Medienauswahl und klare Position; Inspector für Details.
- Bezug zu Master-IDs: 27, 30, 31.

### PT-26 · Overlay-Clip-Einstellungen öffnen

- **P0 · Fehler**
- Befund: Handy: Werkzeuge > Auswahl > V2 Overlay > Clip-Einstellungen reagiert nicht.
- Abnahme: Inspector/Clip-Einstellungen öffnen zuverlässig, scrollen zum richtigen Bereich, ausgewählter Clip bleibt erhalten.
- Bezug zu Master-IDs: 27, 29, 31.

### PT-27 · Overlay-Darstellung, Transformation, Deckkraft und Sichtbarkeit

- **P1 · Offene Prüfung**
- Befund: V2 auf Timeline sichtbar, tatsächliche Wiedergabe nicht bestätigt; Overlay-Tests auf Nutzerwunsch zurückgestellt.
- Abnahme: V2/V3 Wiedergabe, Position, Größe, Transparenz, Drehung, Effekte, Keyframes und Aus-/Einblenden in Vorschau und Export.
- Bezug zu Master-IDs: 8, 27, 29, 31.

### PT-28 · Übergänge direkt zwischen Clips auswählen

- **P1 · Wunsch**
- Befund: Schwarzblende über Timeline-Raute auf Handy und PC bestanden; Menü schwer auffindbar, weitere Übergänge gewünscht.
- Abnahme: Direktes Kontextmenü an Schnittgrenze, Dauer/Art, Schwarzblende erhalten; echte Bildüberblendung gesondert testen.
- Bezug zu Master-IDs: 8, 30, 31.

### PT-29 · KI-Motivfokus und manueller Hochformat-Ausschnitt

- **P2 · Offene Prüfung**
- Befund: Handy: Einstellungen sichtbar, Nutzer hat manuellen und KI-Test zurückgestellt.
- Abnahme: Einzelclip-Fokus, alle Clips, dunkle Feueraufnahmen, schnelle Bewegung, 9:16 und Vorschau/Export prüfen.
- Bezug zu Master-IDs: 27, 29, 34.

### PT-30 · Android: Editor nach Schließen nicht dauerhaft wieder erreichbar

- **P0 · Fehler**
- Befund: Handy: temporärer content://-Dateizugriff; erneuter Download laut Nutzer nötig.
- Abnahme: Wiederöffnung ohne neuen Download; lokale Alternative prüfen; dauerhafte HTTPS-/Website-Integration erst nach Freigabe.
- Bezug zu Master-IDs: 20, 22, 27.

### PT-31 · Automatische lokale Wiederherstellung

- **P0 · Fehler**
- Befund: V22.32 Handy: nach Schließen leeres Projekt; manuelles Cloud-Öffnen und Autosave funktionierten im konkreten Test.
- Abnahme: Nach Schließen/Neustart letzten Schnitt und Medien zuverlässig wiederherstellen oder transparente Auswahl; kein stiller Verlust.
- Bezug zu Master-IDs: 7, 20, 40, 41.

### PT-32 · Schnitt öffnen, mobile Aktionen und Konfliktauflösung

- **P1 · Offene Prüfung**
- Befund: V22.32 direkte Öffnung schwer zu finden, Mehr Aktionen abgeschnitten; V22.36 direkte Öffnung/Team-Zugang ergänzt, nicht vollständig praktisch bestätigt.
- Abnahme: Schnitt öffnen neben Speichern, mobile Aktionen ohne Überlauf, Konflikt mit neuer Teamversion klar auflösen; niemals still überschreiben.
- Bezug zu Master-IDs: 6, 31, 35, 41, 56.

### PT-33 · Projekt Review: Fassungen, Suche, Ordner-Zuordnung

- **P1 · Offene Prüfung**
- Befund: V22.32 Wunsch: Fassungen/Suche dauerhaft sichtbar und einklappbar, Ordner-Zuordnung einmalig; V22.36 angepasst, erneute Abnahme fehlt.
- Abnahme: Review-Liste standardmäßig offen, manuell einklappbar, Ordner-Zuordnung zentral, neueste Fassung/Filter korrekt.
- Bezug zu Master-IDs: 42, 54, 59, 78.

### PT-34 · Schwarze Vorschaubilder und kryptische Mediennamen

- **P1 · Offene Prüfung**
- Befund: V22.32 Review-Thumbnails schwarz, Videos spielten; nach Restore UUID-artiger Medienname sichtbar. Thumbnail-Hotfix nicht praktisch abgenommen.
- Abnahme: Lesbare Bibliotheks-/Originalnamen und zuverlässige Vorschaubilder bei Cloud und lokalen Quellen; aussagekräftiger Platzhalter bei Fehler.
- Bezug zu Master-IDs: 43, 54, 78.

### PT-35 · Mobile Timeline-Anordnung V22.39 bewahren

- **P1 · Bestätigt**
- Befund: Nutzer: neue Reihenfolge gefällt besser; Vorschau-Steuerung an Vorschau, Schnittbefehle direkt unter Timeline, übrige Bedienelemente darunter.
- Abnahme: Regression auf Handy/PC: genau diese Reihenfolge, keine unnötigen Schnellleisten, Bedienung ohne langen Scrollweg.
- Bezug zu Master-IDs: 6, 27, 29, 30, 31, 51, 52, 53.

### PT-36 · Rückgängig/Wiederholen für korrigierte Schnittbefehle

- **P0 · Offene Prüfung**
- Befund: PC: Undo/Redo stellte versehentlich gelöschte Clips wieder her.
- Abnahme: Nach Korrektur Teilen/Kopieren/Löschen auf allen unterstützten Spuren wiederholen; nur beabsichtigte Änderungen, exakte Wiederherstellung.
- Bezug zu Master-IDs: 8, 30.

### PT-37 · Exportwarnung und vollständige Projekt-/Fassungszuordnung

- **P0 · Offene Prüfung**
- Befund: Früherer Handy-Export mit nicht näher spezifiziertem Hinweis; PC Einzelclip-Export 12,5 s, später vollständiges 39-s-Projekt erfolgreich exportiert. Kein Nachweis eines Dauerfehlers.
- Abnahme: Warnung bei Wiederauftreten erfassen; Ausgabedauer, aktuelle Timeline, Snapshot und Review-Fassung verifizieren.
- Bezug zu Master-IDs: 15, 17, 26, 37, 78.

### PT-38 · Dauerhaft erreichbare Team-Webplattform nach Präsentation

- **P2 · Wunsch**
- Befund: Nutzer nennt https://sacred-flame.totalhumor64.chatgpt.site/#settings als zukünftige Website für Integration.
- Abnahme: Technische Machbarkeit und Berechtigungen prüfen; erst nach Präsentation und Freigabe integrieren; keine produktive Änderung jetzt.
- Bezug zu Master-IDs: 18, 20, 22, 45, 66.

## Korrigierte Fehlermeldung und bestandene Teilprüfungen

- Kein bestätigter Wiedergabefehler an alten Audiopositionen: Nutzer identifizierte versehentliche Doppelbelegung in A2 und A3; Musik aus A2 erfolgreich entfernt. Bei Wiederauftreten erneut isoliert prüfen, nicht als reproduzierten P0 führen.
- V22.39 PC: Audioimport, numerisches Kürzen und Verschieben, Nullgrenze und Kollisionsgrenze, A2-Musik entfernen, Undo/Redo, individuelles Clip-Tempo und Clip-Lautstärke, Schwarzblende bestanden laut Nutzer. Nicht pauschal auf mobile Bedienung oder alle Medien übertragen.
- V22.39 Handy: Layout angenommen, Text erscheint zur gewünschten Zeit, V2 in Timeline eingefügt, Schwarzblende über Timeline funktioniert. Overlay-Ausgabe selbst und KI-Fokus zurückgestellt.
- V22.32 Handy: Audio-Mixer und Fade-Längenbegrenzung bestätigt; Cloud-Upload, Review-Kommentar, manuelles Öffnen, Autosave und Rückkehr aus Review im konkreten Test gelungen; keine vollständige Mehrbenutzerfreigabe.
- Full-HD PC: Einzel- und Mehrclip-MP4 technisch erzeugt; Präzisionsmodus mit konstanten Zeitstempeln. **Visuelle Exportabnahme nicht bestanden** (Ruckeln/Farben); kein Beweis synchroner Bild-Ton-Inhalte. Originalquellen fehlen für die Ursachenanalyse.

## Arbeitsreihenfolge (Vorschlag)

V22.40 Render/Bewegung/Farbe/Qualitätskontrolle; V22.41 Auswahl und sichere Schnittbefehle; V22.42 Audio und Touch; V22.43 individuelle Clip-Einstellungen; V22.44 Vorschau, Text, Overlay, Bedienung; V22.45 Sicherung, Abnahme und Präsentationsstabilität. P0-Datenverlust und Wiederöffnung unabhängig von Versionsfolge priorisieren. Die Präsentation am 13.12. ist Ziel, keine zugesagte Fertigstellung. Website-/produktive Datenbankintegration erst nach Freigabe. Tests immer mit Menüpfad, genauen Schritten und Soll-Ergebnis. Keine Versionssteigerung allein durch Dokumentationsrevision.

---

## Vollständiger unveränderter Master V22.39 (Basis)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.39 (09.12.2026) – Timeline First (mobile)**

Nutzerfeedback: gesamter blau markierter Block unter die Schnittwerkzeuge. Reihenfolge mobil: Timeline → originale Schnittbefehle → Höhenregler, Spurenauswahl, Auswahl bearbeiten, Touch-Zoom/Feinschnitt, Clip-Navigation → Detailbereiche. Vorschau-Steuerung unverändert. Originalelemente und Zustände erhalten; Review-Feedback folgt der Spurenauswahl; Desktop unverändert. Höhenregler-Ziehrichtung an untere Position angepasst. Keine produktive Änderung.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 24 | 24 | 0 |
| Teilweise offen [~] | 52 | 52 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 54 | 54 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Mobile Oberflächenaufgaben weiter bearbeitet, keine Kriterienänderung. 13 Toolbar-, 23 Mobile-, 4 Audio-Bibliotheksprüfungen bestanden; 83 Inline-Syntaxprüfungen. Browsernavigation administrativ blockiert; Geräteabnahme und Android-Wiederöffnung ausstehend.

## Historische Fortführung V22.38 vollständig erhalten

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.38 (09.12.2026) – Mobile Preview & Timeline Layout**

Nutzerfeedback zur V22.37: Fixierung der Schnittbefehle oben gefällt nicht. Die vorhandene Schnittwerkzeugleiste gehört direkt unter die Timeline; die Wiedergabesteuerung bleibt unmittelbar an der Videovorschau. Die originalen Schnittbefehle werden ohne Kopien oder neue Handler direkt nach `.pf181scroll` vor den weiteren Detailbereichen platziert. Primäre Befehle in erster, weitere in wischbarer zweiter Reihe. Originale Vorschau-Steuerungen einschließlich Play, Loop, Scrubber, Clip-/Bildschritte und Zeitsprung bleiben unverändert; mobile CSS-Zeilen umbrechen bei Bedarf. Touch-Umschaltung Scrollen/Verschieben bleibt oberhalb der Spuren. Desktopposition bleibt unverändert. Keine Änderung der Schnittlogik oder Cloud. Geräteabnahme offen.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 24 | 24 | 0 |
| Teilweise offen [~] | 52 | 52 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 54 | 54 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Bearbeitet: 4 (6, 27, 30, 31). Keine Kriterienänderung. P0 36, P1 11, P2 7. Neun neue DOM-Testdouble-Prüfungen, 27 wiederholte gezielte Audio-/Touch-Teilprüfungen, 83 Inline-Syntaxprüfungen bestanden. Keine echte Geräte-/Browserabnahme. Wiederöffnen über temporären Android-Dateizugriff separat offen.

## Historische Fortführung V22.37 vollständig erhalten

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.37 (09.12.2026) – Mobile Timeline Toolbar Correction**

Korrektur gemäß Nutzerfeedback: Gemeint sind die tatsächlichen Timeline-Schnittbefehle (Auswahl, Rasierklinge, Teilen, Duplizieren, Löschen, Undo/Redo usw.), nicht zusätzliche Navigation zu Auswahl, Mixer oder Werkzeugbereichen. Die zusätzliche Schnellleiste V22.36 entfällt. Originalleiste im mobilen Studio-Edit-Bereich unter den Studio-Tabs angeordnet und per CSS sticky; primäre Schnittbefehle zuerst, übrige Befehle in horizontal wischbarer zweiter Reihe. Desktopposition, Bedienelemente, Handler und Zustände werden erhalten. Die reale Geräteabnahme bleibt offen.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 24 | 24 | 0 |
| Teilweise offen [~] | 52 | 52 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 54 | 54 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Bearbeitet: 4 (6, 27, 30, 31). Keine Kriterienänderung. P0 36, P1 11, P2 7. Neun neue DOM-Testdouble-Prüfungen, 27 wiederholte gezielte Audio-/Touch-Teilprüfungen, 83 Inline-Syntaxprüfungen. Kein realer Browser-/Gerätetest; alle anderen Hotfixes bleiben bestehen. V22.33 eingefroren; V22.36 unverändert als Basis erhalten.

## Historische Fortführung V22.36 vollständig erhalten

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.36 (09.12.2026) – Mobile Workflow Hotfix**

V22.33 bleibt byteidentisch als Referenz erhalten. Neue Runtime V22.36 ist ein Hotfix aufgrund praktischer Handytests V22.32 (sichtbarer Timeline-Footer); keine Freigabe der neuen Runtime behauptet.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 24 | +1 netto |
| Teilweise offen [~] | 53 | 52 | −1 netto |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 54 | −1 |

Neu: 0. Neu erledigt: 2 (36, 54; tatsächliche Kernabläufe V22.32 laut Nutzer). Wiedereröffnet: 1 (6; sichtbarer Überlauf). Entfernt: 0. Bearbeitet bzw. neue gezielte Evidenz: 27 (6, 7, 8, 12, 15, 20, 22, 25, 26, 27, 30, 31, 32, 34, 35, 36, 37, 40, 41, 42, 43, 54, 55, 56, 66, 75, 78). Keine abgesenkten Abschlusskriterien. P0 36, P1 11, P2 7. Bereits gespeicherte überlappende Audioclips werden nicht stillschweigend verändert.

## Historische Fortführung V22.35 vollständig erhalten (Status der nummerierten Aufgaben fortgeführt)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.35 (09.12.2026) – Acceptance Blocker & Evidence Completion**

Unveränderte Runtime V22.33. V22.35 ist eine Nachweisrevision; kein neuer Editor-Build. V22.34 vollständig erhalten.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 23 | 0 |
| Teilweise offen [~] | 53 | 53 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 55 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 3 (25, 26, 66; teilweise offen). P0 37, P1 11, P2 7. Keine abgesenkten Abschlusskriterien.

## V22.35 – gezielte Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 25 | Reproduzierbare externe Audioabdeckungsprüfung mit 13 neuen Teilprüfungen, 14 gezielt wiederholten V22.34-Prüfungen; normal und optimiert. CI weiterhin offen. |
| 26 | Drei Fehlpässe des V22.34-Prüfers reproduziert (verkürzte, verspätete und intern unterbrochene Audiospur), trotz korrekter Impulsabstände. Neue Abdeckungsprüfung auf dekodierten Frame-Zeitstempeln vor PCM-Auffüllung. Bestehende Bild-/Lag-Toleranzen unverändert; zusätzlich 100 ms Abdeckungstoleranz für ungekürzten 6-s-Test. Kein Editor-Export. |
| 66 | Eindeutige P0-Nachweiszuordnung, Geräteprotokoll mit konkreten Artefakten und getrennten Freigaben; Originaleditor und ZIP unverändert, V22.34-Paket 23/23 Nutzdateihashes bestätigt. Keine echte Geräte-/Cloud-Abnahme. |

## Historische Fortführung V22.34 (vollständig erhalten)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.34 (09.12.2026) — Release Freeze & Acceptance Evidence**

Laufzeitstand unverändert V22.33; V22.34 bezeichnet die Abnahme- und Nachweisrevision. Kein Runtime-Patch nötig, kein Produktionsrelease.

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 23 | 0 |
| Teilweise offen [~] | 53 | 53 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 55 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 3 (25, 26, 66; alle teilweise offen). Reine Regressionswiederholungen und unveränderte Quellfunktionen werden nicht als bearbeitete Aufgaben gezählt. P0 37, P1 11, P2 7. Keine abgesenkten Kriterien.

## V22.34 – gezielte Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 25 | Neues separat ausführbares Nachweisprüfprogramm mit normaler und optimierter Python-Ausführung; feste Freeze-Prüfsummen und reproduzierbare Positiv-/Negativtests. 14 neue Prüfungen. CI weiterhin nicht nachgewiesen. |
| 26 | Reproduzierter Fehlpass des alten A/V-Messprogramms mit Python -O bei gemeinsam um 200 ms verschobenen Ereignissen; bedingte Prüfungen statt assert, Dateihash im Bericht. Positiv-/Negativfälle normal und optimiert bestanden. Keine echte Editor-Exportmessung. |
| 66 | Exakte Referenzprüfung gegen unabhängige fest hinterlegte SHA-256-Werte statt nur intern konsistentem Manifest; Originalarchiv und acht Dateien bestätigt; falsches neu gepacktes Archiv abgewiesen. Abnahmeprotokoll bindet Messung an Datei, Gerät und Laufzeitversion; echte Geräte-/Cloud-Nachweise fehlen. |

## Historische Fortführung V22.33 (vollständig erhalten)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.33 (09.12.2026) — Presentation Quality Gate**

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 23 | 0 |
| Teilweise offen [~] | 53 | 53 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 55 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 8 (7 teilweise offene, 1 zuvor erledigte; IDs 7, 12, 16, 19, 25, 26, 57, 66). Regressionswiederholungen allein zählen nicht. P0 37, P1 11, P2 7. Keine abgesenkten Kriterien. Kein Produktionsrelease. Nr. 18 und 24 noch offen.

## V22.33 – gezielte Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 7 | Medienzuordnung und ID-Erzeugung vor jeder Projektmutation vorbereitet; Fehler dabei lassen alten Projektstand und Exportnachweis unverändert. Entfernung des Player-src isoliert. Drei VM-Tests, keine echte Wiederherstellungsabnahme; alter Abschlussumfang bleibt. |
| 12 | Fehlgeschlagene Audio-Track-Kopie bei addTrack-Fehler separat stoppen; ursprünglicher Fehler und weitere Track-Bereinigung bleiben erhalten. Drei VM-Tests, kein realer Export. |
| 16 | Unveränderte Script-Reihenfolge; 244 Teile extrahiert und byteidentisch gebaut. Kleine lokale Vorbereitung/Commit-Trennung, keine vollständige Modularisierung. |
| 19 | Track-Bereinigung auch bei verweigertem addTrack; Originaltracks nicht gestoppt. Kein Browser-RAM- oder Langzeitnachweis. |
| 25 | Alle 36 bisherigen Prüfaufrufe und zwei neue Gate-Aufrufe mit Exit 0 in getrennten Gruppen; neuer Offline-Paketprüfer mit sieben Negativ-/Positivfällen. CI bleibt offen. |
| 26 | 11 gezielte VM-Funktionsprüfungen, 7 Paketprüfer-Tests, reales Release-ZIP separat vermessen und verifiziert; A/V-Soll-/Negativreferenz wiederholt. Keine Gerätefreigabe. |
| 57 | Neue reproduzierbare Auswahl-/Export-/Wiederherstellungs-Fehlerprüfungen mit Testdoubles; drei echte Browsernavigationen administrativ blockiert. |
| 66 | Exakt abgegrenztes Präsentationspaket mit SHA-256-Prüfer, 7/7 Nutzdateien geprüft. WebM und MP4-Reserve erneut dekodiert. Reale Geräte-/Cloud-Freigabe offen. |

## Historische Fortführung V22.32 (vollständig erhalten)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.32 (09.12.2026) — Presentation Release Candidate**

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 23 | 0 |
| Teilweise offen [~] | 53 | 53 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 55 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 11 (10 teilweise offene, 1 zuvor erledigte Aufgabe: 7, 12, 15, 16, 19, 22, 25, 26, 37, 57, 66). P0 37, P1 11, P2 7. Keine abgesenkten Abschlusskriterien; Nr. 18 und 24 noch offen. Kein Produktionsrelease. Regressionswiederholungen allein zählen nicht als bearbeitete Aufgaben.

## V22.32 – gezielte Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 7 | Projektöffner validiert zuerst und invalidiert den alten Exportnachweis vor der Modellmutation. Revoke- und load-Ausnahmen isoliert. Fünf VM-Loaderprüfungen, kein echter Geräte-/Neustarttest. Historischer Abschluss bleibt im bisherigen Umfang. |
| 12 | Exportvorbereitung einschließlich MIME, Preview-Stop und Nachweisinitialisierung kontrolliert fehlerwerfend; Fehler wird angezeigt. Optionaler Scrollfehler verwirft fertigen Export nicht; keine reale Aufnahme bestätigt. |
| 15 | Nachweisinitialisierung muss erfolgreich sein; Bereinigungsfehler verdecken den ursprünglichen Exportfehler nicht mehr. |
| 16 | 81 Scriptpositionen/244 Teile erneut extrahiert und byteidentisch gebaut; keine neue Laufzeitarchitektur, vollständige Zustandsentkopplung weiterhin offen. |
| 19 | Fehlgeschlagene URL-Freigabe/Video-load im Projektöffner unterbrechen übrige Modell- und UI-Initialisierung nicht. Kein RAM-/Langzeitnachweis. |
| 22 | Zusätzliche eigenständige H.264/AAC-Demo ohne Netz, aus WebM umkodiert. Unabhängig 96 Frames und 4,017667 s PCM dekodiert; Gerätekompatibilität noch nicht bestätigt. |
| 25 | 628 historische PASS aus getrennten Läufen, RC-Gruppe 2/2 mit 18 PASS; gemeinsamer historischer Lauf vor Demux-Fertigstellung durch Toolzeitlimit unterbrochen, Demux separat Exit 0. Externe CI offen. |
| 26 | 11 gezielte RC-Fehler-Injektionen, 7 Offline-/Integritätsprüfungen; 80 ms Sollreferenz/160 ms Negativkontrolle erneut korrekt bewertet. Keine echte Export- oder Freigabemessung. |
| 37 | Vorheriger Exportnachweis wird vor Projektmutation invalidiert; bei Fehler kein Modellwechsel. Staged Result wird bei Fehler des Benennungsvorgangs und Nachweisbereinigung in VM-Testdouble nicht freigegeben. Keine reale Veröffentlichung. |
| 57 | Drei Browser-Navigationsversuche administrativ blockiert. Neue tatsächliche Quellfunktions-Tests mit Testdoubles und reproduzierbare RC-Gruppe; kein E2E-Abschluss. |
| 66 | Dreistufige Präsentationsreserve (WebM-HTML, MP4-HTML, MP4-Datei), separater kompakter Release-ZIP und Prüfsummen; Freigabe am tatsächlichen Gerät ausstehend. |

## Historische Fortführung V22.31 (vollständig erhalten)

# Phoenix Flames Editor – Fortlaufende Master-Checkliste

**Fortführung V22.31 (09.12.2026)**

78 Aufgaben, 23 erledigt im dokumentierten Umfang, 53 teilweise offen, 2 noch offen; 55 verbleibend. Keine Produktionsfreigabe.

## Aktive Statusübersicht – V22.31

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 23 | 23 | 0 |
| Teilweise offen [~] | 53 | 53 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 55 | 55 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 9 bestehende teilweise offene IDs (12, 15, 16, 19, 25, 26, 37, 57, 66). P0 37, P1 11, P2 7. Keine abgesenkten Abschlusskriterien; Nr. 18 und 24 vollständig offen. Regressionswiederholungen allein zählen nicht als bearbeitete Aufgaben.

### V22.31 – Einzelne Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 12 | Recorder-Finalisierung wird auch bei Fehler im Vorschau-Wrapper versucht; WebM-Fallback stoppt Tracks unabhängig voneinander. Zwei VM-Exportprüfungen, kein echter Export. |
| 15 | Ergebnis-URL wird vor optionaler Nachweisbereinigung gelöst; bei Fehler der Nachweisbereinigung wird die alte Download-UI trotzdem entfernt und der Fehler weitergegeben. Keine echte Export- oder Cloud-Abnahme. |
| 16 | 81 geordnete Scriptpositionen (80 inline, 1 extern) als 244 Quelldateiteile mit SHA-256-Manifest; Rekonstruktion ohne Ausgangs-HTML byteidentisch. Statisches explizites window-Inventar, vier bekannte stopPreview-Wrapper und Fehlerisolierung. Keine vollständige Modularisierung der historischen Wrapper, globalen Zustände und Closure-Abhängigkeiten; bleibt teilweise offen. |
| 19 | Musikknotenreferenz vor stop/disconnect gelöst; beide Aufrufe isoliert. Wiederholte Freigabe und Fehler-Injektion im VM-Testdouble. Keine Browser-Langzeit-/RAM-Abnahme. |
| 25 | 608 historische PASS und 32/32 Abschlussmeldung im lokalen Log (äußeres Tool-Zeitlimit, Exit nicht bestätigt), 12 neue Node- und 8 Build-Prüfungen in separater Architekturgruppe 2/2 mit Exit 0. Selektierbare Prüfgruppen, externe CI offen. |
| 26 | Acht Build-Integritätsprüfungen; manipulierte, fehlende und vertauschte Teile abgelehnt. Historische unabhängige A/V- und Demux-Prüfungen erneut protokolliert. Keine Produktionsfreigabe. |
| 37 | Ergebnis- und Downloadbereinigung unabhängig von revoke/load; Fehler des Nachweis-Hooks wird weiterhin weitergegeben. Staged Export bleibt bei Hook-Fehler nicht freigegeben. Keine reale Veröffentlichung. |
| 57 | Neue reproduzierbare VM-Lifecycle- und Buildtests; beide echte Browseraufrufe administrativ blockiert, kein E2E-Nachweis. |
| 66 | Historische Abnahmebericht-Kompatibilität bis 22.31 erhalten und statisch geprüft; Offline-Demo identisch eingebettet und unabhängig dekodiert. Geräte- und Teamabnahme weiterhin offen. |

## Historische Fortführung V22.30 (erhalten)


**Fortführung V22.30 (09.12.2026)**

78 Aufgaben, 23 erledigt im dokumentierten Umfang, 53 teilweise offen, 2 noch offen; 55 verbleibend. Keine Produktionsfreigabe.

## Aktive Statusübersicht – V22.30

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 22 | 23 | +1 |
| Teilweise offen [~] | 54 | 53 | -1 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 56 | 55 | -1 |

Neu: 0. Neu erledigt: 1 (67). Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 8 IDs (16, 19, 25, 26, 60, 61, 67, 68); alle zuvor teilweise offen. P0 37, P1 11, P2 7. Keine abgesenkten Abschlusskriterien; Nr. 18 und 24 vollständig offen.

### V22.30 – Einzelne Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 16 | Gemeinsame geparste Codec-Konfiguration, binäre mdat-Suche und separat extrahierbarer Entwicklerkern mit identischem Rebuild; vollständige Modularisierung offen. |
| 19 | Ressourcenmessung der isolierten Parser-Serie; keine Browser-Langzeitmessung. |
| 25 | 492 historische Node-Teilprüfungen und 116 neue Demuxer-Teilprüfungen bestanden; zusätzliche gemeinsame Wiederholung durch Zeitlimit unterbrochen, getrennte erfolgreiche Läufe dokumentiert. Externe CI offen. |
| 26 | Reproduzierbare Mutationsserie, positive/negative unabhängige A/V-Referenzen; keine vollständige Produktionsfreigabe. |
| 60 | Gültige AVC- und HEVC-Pakete gegen FFprobe; NAL-Konfigurationsgrenzen validiert, native Dekodierung offen. |
| 61 | Sub-Mikrosekunden-Zeitstempel vom linearen Index ausgeschlossen; bestehende 4K-Referenz unverändert. Browser-VFR-Export offen. |
| 67 | Abschluss im festgelegten strukturellen Demuxer-Umfang: gezielte fehlerhafte MP4-Boxen, Tabellen, Zeitstempel, Offsets, Edit-Listen sowie deterministischer Zufallskorpus, Ressourcenbegrenzung und gültige Referenzen. Keine fälschliche lineare Indexfreigabe bei 108 gezielten Fehlerfällen. Zufallsmutationen mit Index bedeuten keine bestätigte Nutzdatenintegrität. |
| 68 | Strengere Fehlermeldungen und Trennung Metadaten/linearer Index; keine reale Geräteabnahme. |

## Historische Fortführung V22.29 (erhalten)


**Fortführung V22.29 (09.12.2026)**

78 Aufgaben, 22 erledigt im dokumentierten Umfang, 54 teilweise offen, 2 noch offen; 56 verbleibend. Keine Produktionsfreigabe.

## Aktive Statusübersicht – V22.29

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 22 | +1 |
| Teilweise offen [~] | 55 | 54 | -1 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 57 | 56 | -1 |

Neu: 0. Neu erledigt: 1 (69). Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 9 IDs (7, 12, 20, 25, 26, 37, 57, 68, 69), davon 8 zuvor offen/teilweise und eine historisch erledigte. Alle 78 bisherigen Anforderungen erhalten; keine Abschlusskriterien abgesenkt. P0 37, P1 12, P2 7. Nr. 18 und 24 vollständig offen. Die Bewertung aller 57 Restaufgaben nach primärem Abschlussblocker ist in der aktuellen Priorisierung dokumentiert.

### V22.29 – Einzelne Entwicklungsnachweise

| ID | Änderung / Nachweis |
|---|---|
| 7 | Schutz vorhandener Schnittdaten ohne Hauptvideo: drei lokale Öffnungswege nutzen denselben Inhaltsprädikator; StartFresh bei laufendem Import/Restore gesperrt. Historischer Abschluss bleibt im bisherigen Umfang erhalten; keine neue vollständige Browserabnahme. |
| 12 | Exportstart während Import oder Wiederherstellung verhindert; Fehler einzelner Track-stop-Aufrufe überspringen weitere Freigaben nicht; Ergebnislink bei Ladefehler entfernt. Tatsächlicher Exportcode im VM-Testdouble geprüft. |
| 20 | Autosave und StartFresh erkennen auch Text-, Musik-, Marker- und Zusatzspur-only-Projekte; leere Sitzung überschreibt Primärsicherung weiterhin nicht. Browserpersistenz bleibt offen. |
| 25 | 28/28 lokale Prüfaufrufe und 492/492 Node-Teilprüfungen, externe CI weiterhin offen. |
| 26 | Unabhängige MP4-Positiv-/Negativkontrolle erneut ausgeführt; 8 Farbvarianten unabhängig dekodiert und FFprobe-Rohbitstreamvergleich. Kein echter Editor-Export. |
| 37 | Ergebnisbereinigung entfernt Download-Link vor Medien-Reset; gescheiterter load()-Aufruf lässt keinen alten Download sichtbar. Serverseitiger Nachweis bleibt offen. |
| 57 | Reproduzierbare Tests der Export-/Wiederherstellungslogik, 8 reale Farbdateivarianten; Browserzugriff erneut blockiert, kein E2E-Nachweis. |
| 68 | Farbanzeige unterscheidet Widerspruch, unvollständige und ungültige SPS-Signale; Range-Widerspruch auch ohne vollständige VUI-Angabe sichtbar. UI statisch integriert, reale Geräteprüfung noch offen. |
| 69 | Abschluss im ausdrücklich definierten Metadatenumfang: AVC 8 Bit BT.709 und HEVC 10 Bit BT.2020/HLG mit je vier Container-Varianten (übereinstimmend, widersprüchlich, nicht spezifiziert, nicht vorhanden); Rohbitstream unabhängig per FFprobe bestätigt und je Variante byteidentisch, 12 Frames je Datei dekodiert. 13 gezielte Prüfungen inkl. Matrix 0 und Range-Konflikt; Diagnose zeigt Konflikte ohne Tone-Mapping. Physische UI-/Decoderabnahme bleibt in 22/60/68, keine Produktionsfreigabe. |

## Historische Fortführung V22.28 (unverändert erhalten)

**Fortführung V22.28 (09.12.2026)**

78 Aufgaben (alle 78 übernommen). 21 erledigt im dokumentierten Testumfang, 55 teilweise offen, 2 noch offen. 57 verbleibend. Keine Produktionsfreigabe.

## Historische Statusübersicht – V22.28

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 55 | 55 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 57 | 57 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 10 bestehende IDs (7, 12, 15, 20, 25, 26, 37, 57, 66, 78), davon 9 teilweise offene und eine bereits im historischen Umfang erledigte Aufgabe. Unveränderte Priorisierung: 37 P0, 13 P1, 7 P2. Alle alten Anforderungen und Abschlusskriterien bleiben erhalten. Nr. 18 und 24 vollständig offen. V22.9-Masterliste nicht erneut gesucht.

### V22.28 – Nachweise pro bearbeiteter ID

| ID | Änderung / Nachweis |
|---|---|
| 7 | Autorsicherung schützt bei fehlgeschlagener Archivierung vor Überschreiben des Primärslots; echte Wiederherstellung am Gerät offen. |
| 12 | Tatsächlicher Export-Abschluss im VM-Testdouble: spätes Abbrechen während Diagnose und Namensvergabe verhindert Fertigmeldung. |
| 15 | Verworfener Export erhält keine neue Download-Verknüpfung; Namensvergabe ohne wartende Mehrtab-Sperre. |
| 20 | Persistenz-Rückleseprüfung auch für unveränderten Schnittstand, Fehler bei Archivierung oder zwischenzeitlicher Änderung blockiert Schreibvorgang; Caption-only-Stand speicherbar, leere Sitzung bleibt geschützt. |
| 25 | Runner 25/25 Aufrufe, 468 Node-Teilprüfungen, 81 Syntaxprüfungen; externe CI offen. |
| 26 | Unabhängige MP4-Referenz und Negativkontrolle mit zusätzlichem Tonversatz; 180 Frames und Kadenz geprüft; kein Editor-Export. |
| 37 | Vor Abschluss sichtbares Resultat erst nach abschließender Abbruchprüfung; staged URL und Exportnachweis bei Fehler verworfen. |
| 57 | Reproduzierbarer sechssekündiger MP4-Abnahmeclip und unabhängiger Prüfer, dokumentierte echte Browserblockade; kein E2E-Erfolg. |
| 66 | Geräte-/Abnahmeberichte bis V22.28 kompatibel, unveränderte Demo und konkreter Abnahmeplan; keine aktuelle Geräte- oder Teamfreigabe. |
| 78 | Bei belegter lokaler Web-Locks-Sperre eindeutige Zeit/Nonce-Fallbackbenennung statt wartendem Zähler; globale Nummerierung offen. |

## Historische Fortführung V22.27 (unverändert erhalten)

**Fortführung V22.27 (09.12.2026)**

78 Aufgaben (alle 78 übernommen). 21 erledigt im dokumentierten Testumfang, 55 teilweise offen, 2 noch offen. 57 verbleibend. Keine Produktionsfreigabe.

## Historische Statusübersicht – V22.27

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 55 | 55 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 78 | 78 | 0 |
| Verbleibend | 57 | 57 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 10 bestehende IDs (15, 20, 25, 26, 36, 37, 42, 54, 56, 78). Unveränderte Priorisierung: 37 P0, 13 P1, 7 P2. Alle alten Anforderungen und Abschlusskriterien bleiben erhalten; keine Änderung an den 21 historischen Teiltest-Abschlüssen. Nr. 18 und 24 vollständig offen. V22.9-Masterliste nicht erneut gesucht.

### V22.27 – Nachweise pro bearbeiteter ID

| ID | Änderung / Nachweis | Rest |
|---|---|---|
| 15, 37 | Lokale Benennung aus unverändertem Export-Snapshot; Cloud-Revisionsname nur bei bestätigtem exakt passendem gespeicherten Schnittstand. | Echter Editor-Export, Cloud-Verknüpfung am Gerät. |
| 20 | Lokale Sequenz dauerhaft über localStorage, Rückleseprüfung, keine stille Rücksetzung bei Fehlern; Web Locks wenn verfügbar. | Echte Browserpersistenz/Mehrtabprüfung; Speicherlöschung bleibt möglich. |
| 25, 26 | Reproduzierbarer Runner, 453 gezielte Node-Teilprüfungen, 81 Syntaxprüfungen (80 Editor + 1 Demo), 23/23 Aufrufe. | Externe CI und vollständige Browser-/Cloud-Abnahme. |
| 36 | Frische Doppelprüfung der exakten Revision vor Reservierung und nach Storage vor Metadateneintrag; Web Locks für dieselbe Revision im selben Browserkontext. Drei tatsächliche Upload-Pfade mit Testdouble. | Serveratomare Sperre zwischen Geräten, echte Cloud-Tests, Bereinigung bei Live-Fehlern. |
| 42, 54 | Projektordner, exaktes Schnittprojekt und Namenssuche kombinierbar; innerhalb eines Schnittprojekts absteigende Revisionssortierung, Projekt-/Revisionshinweis und sichtbarer Mehrfachpublikationshinweis. | Echte Team-Cloud-Filter, Medienwiedergabe und mobile Bedienung. |
| 56 | Filterreset beim direkten Öffnen einer Fassung und nach Veröffentlichung verhindert versteckte Zielversion; bestehende exakte Verknüpfung bleibt erhalten. | Rückkehr/Weiterbearbeitung mit echten Medien und Teamfeedback. |
| 78 | Bibliotheksname auch für lokale Exporte; pro lokaler Quellidentität fortlaufender lokaler Zähler, abweichende Cloud-Revision klar getrennt. | Lückenlose globale Nummerierung pro Original, echte Cloud-Publikation, Browserabnahme. |

## Historische Fortführung V22.26 (unverändert erhalten)

**Fortführung V22.26 (09.12.2026)**

78 Aufgaben (77 übernommen + eine neue Anforderung). 21 erledigt im dokumentierten Testumfang, 55 teilweise offen, 2 noch offen. 57 verbleibend. Keine Produktionsfreigabe.

## Historische Statusübersicht – V22.26

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 54 | 55 | +1 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 77 | 78 | +1 |
| Verbleibend | 56 | 57 | +1 |

Neu: 1 (78, teilweise offen). Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 16 IDs (15 bestehende + 1 neue). Bestehende IDs: 5, 7, 9, 10, 15, 20, 25, 26, 36, 37, 42, 54, 56, 57, 66. Alle 56 zuvor verbleibenden Aufgaben priorisiert, nicht als bearbeitet gezählt. Nr. 18 und 24 vollständig offen. Die drei Anforderungen aus der handschriftlichen Notiz sind über Nr. 42, 54 und 78 erfasst. V22.9-Masterliste nicht erneut gesucht.

## Priorisierung der 56 aus V22.25 übernommenen Restaufgaben

Priorität P0 = Präsentationsrelevanz und Daten-/Exportfehler zuerst; P1 = technische Vertiefung; P2 = abhängig von Zugang/Team oder nachrangige UI. Priorisierung ist keine Erledigung und keine Zusage, alle Aufgaben vor dem 13.12. abschließen zu können.

### P0 – Export und Bild-Ton-Synchronität (8)

Nächster Nachweis: Echter kurzer Export mit Bild-/Tonreferenz; unabhängige Frame-/PCM-Dekodierung, Anfang/Mitte/Ende, Codec und Zeitstempel abgleichen. Messung vor Leistungs- oder Qualitätsfreigabe.

Blocker/Abhängigkeit: Gerät/Browser; lokal Container- und Referenztests möglich.

- Nr. 12: Echtzeitexport unter hoher Belastung
- Nr. 13: Geschwindigkeit des Präzisionsexports
- Nr. 15: Automatische Export-Versionszuordnung
- Nr. 17: Nativer WebCodecs- und MP4-Export
- Nr. 37: Automatische Verknüpfung von Schnittstand und Export
- Nr. 38: Gleichmäßige Bildabstände beim Android-MP4-Export
- Nr. 65: Offline-Audioencoding statt Echtzeit-Opus-Durchlauf
- Nr. 73: Verifizierte Quellbildposition und deterministische Proxy-Bildfolge

### P0 – Wiederherstellung und Systemabnahme (9)

Nächster Nachweis: Reales Öffnen/Speichern/Neustart, Wiederaufnahme mit beschädigtem und gültigem Slot; getrennte lokale und Team-Abnahme; Runner wiederholen und Bericht beilegen.

Blocker/Abhängigkeit: Browser/IDB/CI; Teilprüfungen lokal.

- Nr. 20: Dauerhafte Browserspeicherung
- Nr. 22: Geräte- und Browserkompatibilität
- Nr. 25: Automatisierte Testpipeline
- Nr. 26: Automatische Qualitätskontrolle
- Nr. 57: Realitätsnahe automatisierte End-to-End-Testumgebung
- Nr. 64: Gerätespezifische Leistungsgrenzen
- Nr. 66: Cloud-/Geräte-Freigabematrix mit Belegen
- Nr. 71: Persistente Render-Zwischenstände und sichere Auftragswiederaufnahme
- Nr. 74: Vollständige Integritätsprüfung des Render-Checkpoint-Manifests

### P0 – Präsentations- und Touch-Abläufe (9)

Nächster Nachweis: Auf Android und Desktop Medienwahl, Touch-Trimmen, Timeline, Live-Vorschau, Ausklappen, Vollbild und beide Orientierungen vollständig durchspielen; Layout/Bedienung dokumentieren.

Blocker/Abhängigkeit: Physische Geräte/Browser.

- Nr. 27: Eigenständige mobile Bedienoberfläche
- Nr. 29: Live-Vorschau für Smartphones optimieren
- Nr. 30: Mobile Timeline und Touch-Steuerung
- Nr. 31: Werkzeugmenüs und ausklappbare Bedienfelder
- Nr. 32: Redundante Navigationselemente entfernen
- Nr. 33: Mobile Vollbild- und Fokusansicht
- Nr. 34: Hoch- und Querformat optimieren
- Nr. 43: Vorschaubilder für jeden Clip in der Medienbibliothek
- Nr. 59: Kompakter Team-Review-Projekt-/Clipwähler

### P0 – Projekt-/Review-Arbeitsablauf (8)

Nächster Nachweis: Mit Testprojekt speichern, veröffentlichen, Ordner filtern, Feedback erfassen, exakte Revision weiterbearbeiten und zurückkehren; Konflikt und Abbruch verifizieren.

Blocker/Abhängigkeit: Echte Teamkonten und Storage; keine Live-Publikation vor Freigabe.

- Nr. 36: Projekt Review direkt aus dem Schnittstudio veröffentlichen
- Nr. 41: Automatische Cloud-Sicherung der Schnittstände optimieren
- Nr. 42: Echte Projektordner in der Team Cloud (z. B. Ostern, Weihnachten, Lumagica), anklickbar mit allen zugeordneten Clips
- Nr. 48: Projektübersicht im Team Review mit gleichen anklickbaren Projektordnern und Clipansicht wie Team Cloud
- Nr. 54: Veröffentlichte Schnittfassung direkt im Projekt Review ansehen
- Nr. 55: Im Projekt Review direkt zeitbezogene Wünsche, Änderungen, Kommentare, Musikvorschläge/Musikfreigaben und Schnittfreigaben erfassen
- Nr. 56: Veröffentlichte Schnittfassung mit exakt verknüpftem Schnittstand und zugehörigem Feedback wieder ins Schnittstudio übernehmen und weiterschneiden (keine stillschweigende Überschreibung). V20.55: zentraler Button und Einzelkommentar öffnen die gespeicherte verknüpfte Revision mit allen fünf Feedbackarten, Antworten, Änderungsstatus und Musikzustimmungen. Zeitmarken nur bei passender Timeline; nach Änderungen lesbare Referenz mit Aktualisierung. Rückkehr zur selben Videofassung ohne Überschreiben des lokalen Schnitts. Vor dem Öffnen Bestätigung und lokale Schnittdaten-Sicherung; Medien selbst nicht Bestandteil der Sicherung. Abbruch, fehlende Revision, geänderte Auswahl, parallele lokale Bearbeitung und Abruffehler lokal geprüft. Echte Cloud-Medien-Downloads, Mehrbenutzerbetrieb und automatisierte Export-Verknüpfung offen.
- Nr. 58: Projektweite Feedbackübersicht in Team Cloud

### P0 – Musikalische Kernfunktionen (2)

Nächster Nachweis: Lineare und Equal-Power-Crossfades hören und exportieren, Sperren/Undo und Metronom prüfen, Beat-Raster an realer Musik bestätigen.

Blocker/Abhängigkeit: Browser/Audioausgabe.

- Nr. 75: Kontrollierte Audio-Crossfades in Zusatzspuren
- Nr. 76: Rhythmusnavigation, Metronom und transparente Rasterdiagnostik

### P1 – Technische Vertiefung (13)

Nächster Nachweis: Je Aufgabe gezielt: Architektur/Toolchain/Stress (16,19,23); Codec/Cadence/Cache/Mux/Robustheit/Farbe (60–63,67–70,72) mit gültigen und fehlerhaften Referenzen; annotierte echte Musik (77).

Blocker/Abhängigkeit: Teilweise lokal möglich; native Decoder, Langzeittests und realer Musikkorpus fehlen.

- Nr. 16: Vereinheitlichung der Codearchitektur
- Nr. 19: Langzeit- und Arbeitsspeichertests
- Nr. 23: Entwicklungswerkzeuge vollständig installieren
- Nr. 60: AVC B-Frames und HEVC-Demuxer
- Nr. 61: Variable und nichtganzzahlige Bildraten
- Nr. 62: Proxy-Cache nach Qualität und Bildrate versionieren
- Nr. 63: Segmentweise Encodierung und Streaming-Mux
- Nr. 67: Robustheit und Fuzz-Tests des Medien-Demuxers
- Nr. 68: Unabhängige Medien-Dateidiagnose vor Import
- Nr. 69: Abgleich von Container- und Bitstream-Farbsignalisierung
- Nr. 70: Tabübergreifende Proxy-Cache-Kohärenz und Konfliktmanagement
- Nr. 72: Metadatenindex für speicherschonende Proxy-Cache-Verwaltung
- Nr. 77: Unabhängiger Referenzkorpus für musikalische Beat- und Downbeat-Qualität

### P2 – Zugang, Infrastruktur und nachrangige Cloud-Funktionen (7)

Nächster Nachweis: Kapazitäts- und Auth-Prüfung mit berechtigten Testkonten; echter Mehrbenutzerbetrieb; Repository/CI erst mit freigegebenem Ziel; Verbindung, Kürzel und Hinweise im echten Login prüfen.

Blocker/Abhängigkeit: Zugang/Team/Freigabe; keine produktive Änderung.

- Nr. 14: Cloud-Speicherreservierung
- Nr. 18: Mehrbenutzerbetrieb (Dennis, Aphi, Lena)
- Nr. 21: Erweiterte Authentifizierungssicherheit
- Nr. 24: Privates GitHub-Repository einrichten
- Nr. 45: Cloud-Einstellungen in den Login bzw. einen separaten Verbindungsdialog verschieben
- Nr. 46: Dezentes Namenskürzel unten rechts am Clip (gewünschte Beispiele B/A/L)
- Nr. 47: Keine wiederholten Hinweise „Cloud-Einstellungen bereits eingerichtet“ im Team Review

### Neue Anforderung (P0)

- Nr. 78: Bibliotheksbasierte Schnittfassungsnamen; Projektordner/Filter als Teilanforderungen unter 42 und 54. Revisionsnummern stabil; Lücken und Mehrbenutzer-Kollisionen noch klären.

---

**Historischer Stand V22.25 (09.12.2026)**

77 Aufgaben unverändert im Bestand. 21 erledigt im dokumentierten Testumfang, 54 teilweise offen, 2 noch offen. 56 verbleibend. Keine Produktionsfreigabe. V22.24 ist direkte Grundlage; V22.9-Masterliste nicht erneut gesucht.

## Historische Statusübersicht – V22.25

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 54 | 54 | 0 |
| Noch offen [ ] | 2 | 2 | 0 |
| Gesamt | 77 | 77 | 0 |
| Verbleibend | 56 | 56 | 0 |

Neu: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 12 bestehende IDs (5, 8, 10, 16, 22, 26, 31, 57, 65, 66, 76, 77), davon 3 zuvor erledigt und 9 teilweise offen. Noch offen: 18 und 24. Der reproduzierte Half-Time-Fehler der 174-BPM-Referenz ist korrigiert (F1 0,667 → 1,0); dies schließt Nr. 76/77 nicht vollständig ab. 17 neue und 388 wiederholte Node-Teilprüfungen; unabhängige A/V-Referenzprüfung zusätzlich, nicht doppelt gezählt. Keine neue Master-ID: alle Arbeiten gehören zu bestehenden Kriterien.

## Historische Statusübersicht – V22.24

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 53 | 54 | +1 |
| Noch offen [ ] | 3 | 2 | −1 |
| Gesamt | 77 | 77 | 0 |
| Verbleibend | 56 | 56 | 0 |

Neu hinzugekommen: 0. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet (neue Entwicklungs- oder Prüfnachweise): 13 bestehende IDs: 5, 8, 10, 16, 22, 26, 30, 31, 57, 65, 75, 76, 77. Davon 3 zuvor erledigt (5, 8, 10; Nachweise ergänzt, Status unverändert), 9 zuvor teilweise offen, 1 zuvor noch offen (77). Nr. 77 wechselt ausschließlich wegen implementierter unabhängiger Referenzbewertung von noch offen zu teilweise offen; synthetische Rhythmusstücke ersetzen keinen Korpus realer Musik. Noch offen: 18 und 24. 33 neue Teilprüfungen sind keine neuen Master-Aufgaben.

## Historischer Stand V22.23 (09.12.2026)

74 übernommene + 3 neue Aufgaben = 77. 21 erledigt im dokumentierten Testumfang, 53 teilweise offen, 3 noch offen. 56 verbleibend. Keine Produktionsfreigabe. V22.22 und V22.22-R1 sind direkte Grundlagen. V22.9-Masterliste nicht erneut gesucht.

## Historische Statusübersicht – V22.23

| Status | Beginn | Ende | Veränderung |
|---|---:|---:|---:|
| Erledigt [x] | 21 | 21 | 0 |
| Teilweise offen [~] | 51 | 53 | +2 |
| Noch offen [ ] | 2 | 3 | +1 |
| Gesamt | 74 | 77 | +3 |
| Verbleibend | 53 | 56 | +3 |

Neu: 75–77; davon 75 und 76 teilweise offen, 77 noch offen. Neu erledigt: 0. Wiedereröffnet: 0. Entfernt: 0. Bearbeitet: 10 bestehende IDs (5, 8, 10, 16, 22, 26, 30, 31, 57, 65) und zwei neue IDs (75, 76), insgesamt 12. Neue Aufgaben sind keine zusätzlichen Statuskategorien. Noch offen: 18, 24, 77. Teilweise offen und erledigt gemäß den Regeln der Statusrevision; 28 neue Teilprüfungen zählen nicht als 28 neue Aufgaben.

## Historische Statusübersicht – V22.22-R1 (Statusrevision)

| Status | Anzahl | Anteil |
|---|---:|---:|
| Erledigt im dokumentierten Testumfang [x] | 21 | 28,4 % |
| Teilweise offen [~] | 51 | 68,9 % |
| Noch offen [ ] | 2 | 2,7 % |
| Gesamt | 74 | 100 % |

**Versionsbewegung V22.21 → V22.22:** 0 neue Master-Aufgaben, 0 neu abgehakte Master-Aufgaben, 0 entfernte Aufgaben. 53 insgesamt nicht abgeschlossen. 34 neue Teilprüfungen sind keine neuen Master-Aufgaben. Die bisherigen 53 gemischten offenen Einträge werden erstmals getrennt; dies ist eine Klassifikation, kein neuer Funktions- oder Freigabenachweis.

**Definitionen:** Erledigt = bestehender dokumentierter Abschluss innerhalb des jeweiligen Testumfangs (keine Produktionsfreigabe). Teilweise offen = konkrete Umsetzung, vorbereitende Implementierung oder dokumentierte Teilprüfung vorhanden, mindestens ein Abschlusskriterium fehlt. Noch offen = keine direkte Ausführung bzw. Umsetzung der Kernaufgabe nachgewiesen. Neu = erstmals vergebene Master-ID in der jeweiligen Version, zusätzlich zum Bearbeitungsstatus; nicht doppelt in der Gesamtsumme zählen.

**Noch offen:** Nr. 18 (realer Mehrbenutzerbetrieb), Nr. 24 (privates GitHub-Repository). Vorbereitende Geräte-/Android-Diagnostik (Nr. 38, 64) zählt konservativ als teilweise offen, nicht erledigt. Historische Teilabschlüsse wurden nicht neu freigegeben.

**Regel für jede Folgeversion:** Gesamtbestand zu Beginn und Ende, erledigte/teilweise offene/noch offene Aufgaben, neu hinzugekommene IDs, neu erledigte IDs, wiedereröffnete IDs sowie insgesamt verbleibende Aufgaben separat ausweisen. Neue IDs fortlaufend vergeben, den Bearbeitungsstatus unabhängig vom Neu-Kennzeichen führen und Statusänderungen mit Belegen dokumentieren. Neue Tests und bearbeitete bestehende IDs getrennt zählen. Keine neue Abschlussmarkierung ohne Nachweis.

## Verbindliche Entwicklungsregeln

- Diese jeweils aktuellste Masterliste ist gemeinsam mit dem neuesten geprüften Editor und seinen Prüfnachweisen die Grundlage jeder weiteren Version.
- Alle bisherigen IDs, Status und Nachweise bleiben erhalten. Neue konkrete Entwicklungsideen werden sofort als offene Aufgaben mit fortlaufenden IDs aufgenommen; Überschneidungen werden mit bestehenden Aufgaben verknüpft bzw. als Teilaufgaben geführt. Keine separate Warteliste und kein Warten auf vollständigen Abschluss.
- Bei jeder Version: vorhandene Aufgaben weiterbearbeiten, neue Ideen bewerten und aufnehmen, betroffene IDs, Tests, Statusänderungen, Blocker und nächste Schritte dokumentieren. Unveränderte Aufgaben bleiben erhalten.
- Nur nach ausreichendem Prüfnachweis abhaken; frühere Teiltest-Abschlüsse sind keine Produktionsfreigabe. Historische Versionen als Archiv behalten, aber nur die neueste Liste ist die aktive Grundlage.
- Bestehende Vorgaben (keine zusätzlichen Kosten, keine Website-Veröffentlichung vor Freigabe, Originaldaten schützen) gelten weiter.

## Aufgaben 1–59 (fortgeführt; historische Nachweise erhalten)


Stand: 08.12.2026. Abgehakte Punkte gelten im jeweiligen Testumfang, nicht als Produktionsfreigabe. Alle bisherigen IDs bleiben stabil. Aktueller Status [x] = im genannten Testumfang erledigt; [~] = teilweise offen; [ ] = noch offen. Historische Statusangaben in Nachweisen bleiben unverändert.

1. [x] Cloud-Abfragen bei großen Datenmengen
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: 11 simulierte Paginierungsfälle bestanden (Regression).
   - V22.5: 11 simulierte Paginierungsfälle erneut bestanden; keine neue Live-Abfrage.
   - V22.4: Paginierung im Layout-/Cloud-Regressionstest simuliert; keine neue Live-Abfrage.
   - V22.3: 11 simulierte Paginierungsfälle erneut bestanden.
   - V22.2: 11 simulierte Paginierungsfälle erneut bestanden; kein Live-Test.
   - V22.1: 11 simulierte Paginierungsfälle erneut bestanden; keine Live-Abfrage.
   - V22.0: 11 simulierte Paginierungsfälle erneut bestanden.
   - V21.9.1: 11 simulierte Paginierungsfälle erneut geprüft; keine neue Live-Abfrage.
   - V21.9: 11 simulierte Paginierungsfälle erneut bestanden; keine Live-Abfrage.
   - V21.8: 11 simulierte Paginierungsfälle erneut bestanden; keine Live-Abfrage.
   - V21.7: 11 simulierte Paginierungsfälle erneut bestanden.
   - V21.6.1: 11 simulierte Paginierungsfälle erneut bestanden; keine echte große Cloud-Abfrage.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 11 Paginierungsfälle, darunter 201 Zeilen; echte große Cloud-Datenmenge nicht erneut erzeugt.
2. [x] Projektimport und Extrembelastung
   - V22.21: Grenz- und Kapazitätsprüfungen mit 40 Zusatzclips, 500 Untertiteln, 100 Markern; bisherige 3000-Clip-Regressionen erneut bestanden.
   - V22.20: 3000 Clipreferenzen/100 Quellmarkierungen gegen bisherige Zuordnung verglichen; Teilung prüft die Projektgrenze vor Mutation.
   - V22.19: 3.000 synthetische Hauptspur-Referenzen mit 9.000 geprüften Positionen (Vorschau-Locator und Exportindex); kein erneuter echter Projekt-Roundtrip.
   - V22.18: 3.000 Hauptspur-Referenzen im isolierten Zähl-/Navigationsvergleich, keine 3.000 separaten Medien oder vollständiger Browser-Roundtrip.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: 3.000 Clipreferenzen erhalten; 3.001 abgewiesen.
   - V22.5: 3.000 Clipreferenzen exakt wiederhergestellt, 3.001 abgewiesen.
   - V22.4: 3.000 Clipreferenzen gespeichert/validiert/wiederhergestellt; 3.001 abgewiesen.
   - V22.3: 3.000 Clipreferenzen exakt wiederhergestellt; 3.001 abgewiesen.
   - V22.2: 3.000 Clipreferenzen erneut exakt wiederhergestellt; 3.001 abgewiesen.
   - V22.1: 3.000 Clipreferenzen exakt gespeichert/neu geöffnet; 3.001 abgewiesen. Keine 3.000 separaten Dateien.
   - V22.0: 3.000 Clipreferenzen exakt wiederhergestellt; 3.001 abgewiesen.
   - V21.9.1: 3.000 Clipreferenzen exakt wiederhergestellt, 3.001 abgewiesen.
   - V21.9: 3.000 Clipreferenzen exakt wiederhergestellt, 3.001 abgewiesen; keine 3.000 separaten Dateien.
   - V21.8: 3.000 Clipreferenzen exakt wiederhergestellt, 3.001 abgewiesen; keine 3.000 separaten Dateien.
   - V21.7: 3.000 Clipreferenzen unverändert wiederhergestellt; 3.001 abgewiesen.
   - V21.6.1: 3.000 Clipreferenzen (313.190 Byte Snapshot) gespeichert/validiert/wieder geöffnet; 3.001 abgewiesen. Keine 3.000 separaten Medien.
   - V21.5: 3.000 Hauptspur-Clips in Desktop-/Mobilbrowser dargestellt, validierter Projekt-Snapshot (313,190 Byte) erneut geöffnet, Clipdaten exakt gleich; 3.001 korrekt abgewiesen. Ein tatsächlich importiertes Testvideo, keine 3.000 einzelnen Originaldateien.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Import eines echten WebM, 100/500/1000 Clips; frühere Extremgrenzen nicht vollständig wiederholt.
3. [x] Datenbankperformance (bisheriger Audit)
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Live-Performance-Advisor: 6 ungenutzte Indizes (Info); bisherige Lastbenchmarks nicht erneut durchgeführt.
4. [x] Cloud-Datenintegrität und Paginierung
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: 11 simulierte Paginierungsprüfungen erneut bestanden.
   - V22.4: Mock-Cloud-Regressionen für Paging, Publishing und Review erfolgreich; keine Live-Datenprüfung.
   - V22.3: Paginierung erneut mit 11 simulierten Fällen bestanden; keine Live-Abfrage.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Paginierung mit fehlender Anzahl, Duplikaten, fehlenden IDs und zusammengesetzten Schlüsseln erneut geprüft; keine neue Live-Abfrage.
   - V22.0: Paginierung 11/11; kein neuer Live-DB-Abgleich.
   - V21.9.1: Paginierung 11/11 und LUT-Projektvalidierung erneut bestanden; kein neues Live-Audit.
   - V21.9: Paginierung 11/11 mit simulierten Antworten; neue LUT-Referenzen im Schnittstand validiert.
   - V21.8: 11 Paginierungsfälle erneut bestanden; kein neues Live-Datenbank-Audit.
   - V21.7: Paginierung erneut mit 11 simulierten Fällen bestanden.
   - V21.6.1: 11 Paginierungsfälle erneut geprüft; keine neue Live-Datenbankabfrage.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Paginierungsfälle plus 3/3 Storage-Metadatenabgleich; keine fehlenden/verwaisten Objekte oder Größenabweichungen.
5. [x] JavaScript-Syntax und grundlegende Logik
   - V22.26: 79/79 Skripte und 430 gezielte Teilprüfungen, 360 alte statische IDs erhalten.
   - V22.25: 79/79 Skripte und 1/1 Offline-Demo syntaktisch geprüft, 405 gezielte Node-Teilprüfungen bestanden.
   - V22.24: 79/79 Editor-Syntax und 1/1 Offline-Demo-Syntax; 33 neue und 355 wiederholte Teilprüfungen. Keine neue Gesamtfreigabe.
   - V22.23: 78/78 Editor-Syntax und 1/1 Demo-Syntax bestanden; 327 Regressionen und 28 neue Teilprüfungen.
   - V22.22: 77/77 Editor-Skripte, Demo 1/1; 327 gezielte Teilprüfungen bestanden.
   - V22.21: 76/76 Editor- und 1/1 Demo-Syntaxprüfungen; 29 neue und 264 wiederholte Teilprüfungen bestanden.
   - V22.20: 75/75 Editor- und 1/1 Demo-Syntaxprüfungen; 28 neue und 236 wiederholte Teilprüfungen.
   - V22.19: 74/74 Editor- und 1/1 Demo-Syntaxprüfungen; 32 neue, 204 wiederholte Teilprüfungen.
   - V22.18: 74/74 JavaScript-Blöcke und 1/1 Offline-Demo; 24 neue gezielte Teilprüfungen, 180 wiederholte Teilprüfungen.
   - V22.17: 74/74 Editor-Syntaxprüfungen, 1/1 Demo; 23 neue gezielte Teilprüfungen und 157 Regressionen bestanden.
   - V22.16: 73/73 Editor-Skripte, 1/1 Offline-Demo-Skript syntaktisch gültig; 157 gezielte Teilprüfungen.
   - V22.15: 72/72 Editor-Skripte syntaktisch gültig; 25 neue und 112 wiederholte gezielte Teiltests.
   - V22.14: 72/72 Editor-Syntax und 1/1 Demo-Syntax; 36 neue Teilprüfungen, 86 wiederholte Teilprüfungen.
   - V22.12: 70/70 Editor-Syntaxprüfungen, 1/1 Offline-Demo; 28 neue gezielte Prüfungen und 35 Wiederholungsprüfungen bestanden.
   - V22.11: 69/69 Skripte syntaktisch gültig; 35 gezielte Teiltests erfolgreich, kein vollständiger Browserlauf.
   - V22.10: 69/69 nichtleere JavaScript-Blöcke syntaktisch gültig; 14 gezielte Logiktests bestanden.
   - V22.8: 69/69 JavaScript-Blöcke syntaktisch gültig; vier allgemeine Regressionen bestanden.
   - V22.7: 69 nichtleere JavaScript-Blöcke syntaktisch geprüft.
   - V22.6: 69 nichtleere JavaScript-Blöcke syntaktisch geprüft.
   - V22.5: 69 nichtleere JavaScript-Blöcke Syntaxprüfung bestanden.
   - V22.4: 69 nichtleere JavaScript-Blöcke syntaktisch gültig; 25 neue Index-/Decoderprüfungen.
   - V22.3: 69 nichtleere JavaScript-Blöcke syntaktisch gültig; 12 Regressionstestskripte bestanden.
   - V22.2: 69 nichtleere JavaScript-Blöcke syntaktisch geprüft, nach letzter Änderung erneut.
   - V22.1: 68/68 nichtleere JavaScript-Blöcke syntaktisch gültig; 12 Regressionsskripte bestanden.
   - V22.0: 67/67 Syntaxprüfungen, 24 Diagnose- und 13 simulierte Speicherprüfungen.
   - V21.9.1: 66/66 JavaScript-Blöcke syntaktisch gültig; 40 Farb- und 9 Browser-Fallback-Prüfungen; exakte GLSL-Shader auf Mesa ES 3.2 kompiliert und ausgeführt.
   - V21.9: 66/66 nichtleere JavaScript-Blöcke syntaktisch gültig; 40 Farbprüfungen.
   - V21.8: 65/65 Syntaxprüfungen, 19 Farbprüfungen, 12 Regressionsskripte sowie weitere Effekt-/Bildtests.
   - V21.7: 65 nichtleere JavaScript-Blöcke einzeln geprüft; 15 neue Audiofälle.
   - V21.6.1: 65 separate Syntaxprüfungen, 22 Präzisionsfälle, 11 Touch-/Branding-Prüfungen; alle finalen Skripte erfolgreich.
   - V21.5: 65 nichtleere JavaScript-Blöcke syntaxgeprüft, 10 Regressionstestskripte nach Korrektur eines versehentlich umbenannten Funktionsnamens im Testadapter erfolgreich; zusätzliche Benchmarks, 30-s-Stress und Projektroundtrip.
   - V21.4: 65 nichtleere JavaScript-Blöcke syntaxgeprüft, 10 abschließende Browser-Skripte erfolgreich. Eine neu eingeführte Namensüberschattung in der Timeline wurde durch die Regression erkannt und korrigiert.
   - Audit V20.58: Neu: 62 nichtleere Scripts syntaxgeprüft, 14 Browser-Skripte nach Testkorrekturen bestanden. Keine umfassende statische Typprüfung.
6. [~] Responsive Benutzeroberfläche (V20.45)

   - V22.36: Wiedereröffnet: Screenshot 15:30 zeigt überlaufenden Mehr-Aktionen-Button in V22.32. V22.36 CSS-Umbruch und Raster; echte Layout-Nachprüfung ausstehend.
   - V22.22: Beat-Zielpunkte, mobile Umbrüche und 44-px-Touch-Ziele implementiert; keine visuelle Browserabnahme.
   - V22.21: Optionale Ripple-Auswahl mit umbrechendem Raster und 44-px-Labelhöhe im Präzisionsdialog. Statischer Sollzustand, kein Browserlayout.
   - V22.20: Einspaltige numerische Präzisionsbearbeitung bei <=600 px; Soll-CSS und statische Struktur geprüft, kein echtes Layout.
   - V22.19: Umbruch der Präzisions-Navigation und 44 px mobile Mindesthöhe als CSS-Sollwert; reale Layoutprüfung blockiert.
   - V22.18: Gezielte CSS-Verbesserungen für Filter und Clipnavigation, mobile Mindesthöhe 44 px als Sollwert; reale Layoutmessung blockiert.
   - V22.17: Gezielte CSS-Anpassungen für Medienkarten, Timeline, Live-Vorschau und Touch-Ziele; keine echte Layoutmessung.
   - V22.16: Responsive CSS für Wartungsbereich und Menü ergänzt; Desktop-/Mobil-Layout noch nicht live geprüft.
   - V22.15: Startdiagnose und Produktionsstatus auf Nutzerwunsch standardmäßig verborgen. Optional über Systemabnahme erreichbar; Layout im echten Browser nicht bestätigt.
   - V22.8: 24 Layoutkombinationen sowie vier Smart-Preview-Viewport-Prüfungen bestanden.
   - V22.7: 24 Layoutkombinationen im UI-Regressionsskript erneut bestanden.
   - V22.6: Responsive UI-Regressionsskript erfolgreich; neue Diagnose im Desktop-Browser geprüft.
   - V22.5: 24 Layoutkombinationen; zusätzliche mobile Cache- und Präzisionsprüfungen bestanden.
   - V22.4: 24 Layoutkombinationen im UI-Test; zusätzlicher mobiler Screenshot des Proxy-Menüs.
   - V22.3: 24 Layoutkombinationen im UI-Test erneut bestanden; vier zusätzliche Smart-Preview-Ansichten.
   - V22.2: 24 Layoutkombinationen im Regressionslauf und gezielte Desktop-/Mobilprüfung.
   - V22.1: 24 Layoutkombinationen im bisherigen Regressionstest und vier zusätzliche Performance-Panel-Viewportprüfungen erfolgreich.
   - V22.0: 24 Layoutkombinationen sowie sechs Diagnose-Dialoggrößen und sechs Präsentationsgrößen geprüft.
   - V21.9.1: 24 Layoutkombinationen und mobile Kamera-Farboberfläche ohne horizontalen Überlauf geprüft.
   - V21.9: 24 Layoutkombinationen; Kamera-Farbpanel bei 390 px ohne horizontalen Überlauf.
   - V21.8: 24 Layoutkombinationen; neues Grading auf 390 px ohne horizontalen Überlauf geprüft.
   - V21.7: 24 Layoutkombinationen nach korrigierter Import-Wartebedingung bestanden.
   - V21.6.1: 24 Layoutkombinationen; sechs Einführungs-/Demo-Bildschirmgrößen; Touch in 844×650 und Präzisionsansicht in 390×844; echter Gerätetest ausstehend.
   - V21.5: 24 Layoutkombinationen im UI-Test sowie 6 Größen in der Präsentationsprüfung bestanden; 390×844-Ansicht mit 3.000 Clips und Clipnummer-Sprung getestet, kein physischer Gerätetest.
   - V21.4: 24 responsive Layoutkombinationen im UI-Test sowie 6 Größen für Einführung/Demo; keine physische Geräteprüfung.
   - Audit V20.58: Neu: 24 Layout-Kombinationen und zusätzliche Review-/Studio-Größen ohne Überlauf in Chromium.
7. [x] Projektwiederherstellung (V20.45)

   - V22.36: Manuelles Öffnen von V2 und V3 einschließlich der Medien vom Nutzer bestätigt. Automatische Wiederöffnung in temporärer content://-Sitzung nicht erfolgreich; getrennt unter Nr. 20.
   - V22.29: Schutz vorhandener Schnittdaten ohne Hauptvideo: drei lokale Öffnungswege nutzen denselben Inhaltsprädikator; StartFresh bei laufendem Import/Restore gesperrt. Historischer Abschluss bleibt im bisherigen Umfang erhalten; keine neue vollständige Browserabnahme. 
   - V22.28: Autorsicherung schützt bei fehlgeschlagener Archivierung vor Überschreiben des Primärslots; echte Wiederherstellung am Gerät offen.
   - V22.26: JSON-Projektimport und Team-Revisionsöffnung nutzen dieselbe bereits vorhandene Wiederherstellungssperre; Gate-Logik geprüft, vollständiger Browser-Roundtrip offen.
   - V22.21: Gemeinsames Undo/Redo für Hauptschnitt, Zusatzspur-Zeitpositionen, Texte, Untertitel, Markierungen in Node-VM; Fehlerfall-Rollback getestet. Kein Live-Persistenznachweis.
   - V22.20: Undo/Redo aus tatsächlich vorhandenem Historiencode in Node-VM; Fehlerfall stellt Schnittdaten, Auswahl, Marker und Historie wieder her; keine dauerhafte Wiederherstellung verifiziert.
   - V22.16: Wartungsbereich verändert Wiederherstellungslogik nicht; Wiederherstellungsbanner bleibt außerhalb sichtbar.
   - V22.15: Zwei lokale Wiederherstellungswege verwenden gemeinsame Sperre mit optionalen Web Locks; Konflikte und Sperrfehler im Testdouble geprüft. Kein globaler Mutex.
   - V22.14: Gemeinsame Sperre beider lokalen Sicherungs-Wiederherstellungswege; Schutz von StartFresh während der Sperre. Testdouble und Quellintegration geprüft; keine echte Wiederherstellung.
   - V22.12: Nur lesende Checkpoint-Diagnose mit Segment-/Manifestprüfung und erneuter Revisionsabfrage; Testdouble, keine echte Browserpersistenz.
   - V22.11: Checkpoint-Rekonstruktion mit 30 extern encodierten VP8-Paketen bytegenau; echter Browserneustart nicht geprüft.
   - V22.10: Checkpoint-Löschung erst nach bestätigter Proxy-Cache-Speicherung; Browserpersistenz nicht geprüft.
   - V22.8: 3.000 Clipdaten erneut wiederhergestellt; persistente Proxy-Zwischenstände separat mit Testdouble geprüft.
   - V22.7: 3.000 Clipreferenzen unverändert wiederhergestellt; Sitzungs-Zwischenstand für Proxy-Aufträge separat eingeführt.
   - V22.6: Wiederherstellungsregression und simulierte Proxy-Cache-Prüfungen bestanden.
   - V22.5: 13 Wiederherstellungsprüfungen und profilgebundene Cache-Wiederherstellung mit simuliertem IndexedDB; kein echter Browserneustart.
   - V22.4: Wiederherstellungsregression und 21 Cache-/Bedienprüfungen; echte Persistenz offen.
   - V22.3: 13 bisherige Wiederherstellungsprüfungen im Regressionsskript erneut bestanden; Proxy-Cache mit simuliertem IndexedDB geprüft.
   - V22.2: 13 Wiederherstellungsprüfungen nach Korrektur des Testselektors/Globals erneut bestanden; Cache-Rückkehr mit simuliertem IDB zusätzlich geprüft.
   - V22.1: 13 Wiederherstellungs-/Fehlerprüfungen und 3.000-Clip-Roundtrip erneut bestanden; echte Cloud-Downloads simuliert.
   - V22.0: 13 bestehende Wiederherstellungstests; neuer synthetischer Projekt-Roundtrip und Testvideo mit SHA-256 im simulierten separaten IDB-Speicher. Echter Neustart offen.
   - V21.9.1: 13 Wiederherstellungsprüfungen, LUT-Snapshot und Wiederherstellung erneut geprüft; echte Browserpersistenz offen.
   - V21.9: 13 bestehende Wiederherstellungsprüfungen und neue LUT-Snapshot-Wiederherstellung mit pixelgleichem Ergebnis.
   - V21.8: 13 Wiederherstellungsfälle erneut bestanden; neue Farbwerte per Settings-Roundtrip und Undo/Redo erhalten.
   - V21.7: 13 Wiederherstellungs-/Fehlerprüfungen erneut bestanden (Cloud simuliert).
   - V21.6.1: 13 Wiederherstellungsfälle und 3.000-Clip-Roundtrip erneut bestanden; Cloud simuliert, keine reale IndexedDB-Persistenz.
   - V21.5: Wiederherstellungsregression mit simuliertem Cloud-Client und validierter 3.000-Clip-Snapshot-Roundtrip bestanden. Kein echter Neustart-/IndexedDB-Test.
   - V21.4: Wiederherstellungs-Regression mit simuliertem Cloud-Client erneut bestanden; keine echte IndexedDB-Sitzungsprüfung.
   - V21.3: Lokale Hintergrundmusik und Originale werden anhand gespeicherter SHA-256-Referenzen geprüft und erneut dekodiert; Musikstart bleibt erhalten. Alte Projektverweise bleiben lesbar. Echte Browserneustarts noch offen.
   - V21.2: Lokale Videomedien aus Cache erneut zugeordnet und dekodiert (IndexedDB-Testdouble); fehlende oder beschädigte Datei blockiert Zuordnung, Schnitt bleibt erhalten. Echter Sitzungswechsel offen.
   - V21.1: Wiederherstellen bei vorhandenem Schnitt verlangt Bestätigung und erfolgreiche lokale Sicherung. Ungültige Primärsicherung mit älterem gültigem Stand, Abbruch und fehlgeschlagene Sicherung geprüft.
   - Audit V20.58: Neu: lokales Speichern und JSON-Sicherung; frühere Wiederherstellungsprüfung nicht vollständig erneut durchgeführt.
8. [~] Videoimport und Timeline-Funktionen

   - V22.41: Zentrale Befehlszuordnung und isolierte A3/A4-Operationen mit neuen VM-Prüfungen; reale Geräteabnahme, gruppierte Auswahl, A2-Integration offen.
   - V22.40: Wiedereröffnet: PC-Praxistest V22.39 zeigt Schneiden/Duplizieren auf V1/A1 trotz ausgewähltem A3 und Lösch-Nebenwirkungen. PT-08–12, 36; Hauptclip-Erfolge bleiben historisch erhalten.

   - V22.36: Nutzer bestätigt Hauptclip teilen, löschen, Undo/Redo und Vorschau; Zusatzton-Bewegungsfehler unter 30.
   - V22.25: Oktav-Kandidaten für Beat-Schnittwerkzeuge; die bewusste Übernahme einer Alternative invalidiert alte Schnittvorschläge, Originaldaten und History bleiben unverändert; tatsächliche Bedienung offen.
   - V22.24: Equal-Power pro Blendkante, Quell- und Positionsdaten unverändert. Tatsächlicher Validator, Normalisierung und Schnitt-Historie im isolierten VM-Test geprüft; Browserbedienung offen.
   - V22.23: Beat-Navigation ohne Wrap-around; 2.000 Suchabgleiche im Raster mit 8.000 Punkten.
   - V22.22: Beat-Magnet optional; Beat-Raster mit Cue/Loop, Zielzeiten, Bildrasterabweichung und Quellenmarker-Schutz; 3.000 Kandidatensuchen gegen Referenz abgeglichen.
   - V22.21: Opt-in Ripple bei Präzisionsbearbeitung: pro V2/V3/A3/A4, Untertitel, Texte, lokale absolute Marker; Sperren und Konflikte respektiert, Originalzeitbereiche und Keyframes erhalten. Keine globale automatische Verschiebung.
   - V22.20: Numerischer Start/Ende- und Tempo-Modus, Vorher/Nachher-Projektlänge, deterministische Markerzuordnung bei normaler/gleichmäßiger Teilung. Clipgrenzen und Metadaten erhalten.
   - V22.19: Korrektur der um 1 ms vorgezogenen Clipgrenze in Locator, Exportindex und Wiedergabe-Einstieg; nächster Clip am Projektende ohne Rücksprung. Drei neue Navigationsaktionen, I/O-Kürzel, keine Schnittdatenänderung durch Navigation.
   - V22.18: Kombinierte Original-/Hauptspurfilter, Verwendungszähler, zyklische Navigation zur nächsten Verwendung, Clipnummern auch bei kleinen Projekten. Fehlendes Original wird ausgewählt, ohne ungültigen Seek.
   - V22.17: Lokale Mediensuche blendet ausschließlich Karten aus; Abspielkopfzentrierung verändert nur horizontalen Scrolloffset, keine Schnittdaten.
   - V22.12: Isolierte Demo-Vorschau mit synthetischem WebM, Schnittbereich und Reset; echte Editor-Timeline nicht neu geprüft.
   - V22.8: Zwei vollständige 4K-Proxys mit Ton; eine intermittierende falsche letzte Quellbildposition im Wiederholungsvergleich gefunden (siehe 73).
   - V22.7: 266 Bilder bei acht CFR-Profilen, 90 Bilder im tonlosen 4K-Proxy, 120 Bilder im Wiederaufnahmetest; Originalexport weiterhin unabhängig.
   - V22.6: Unabhängige MP4-Diagnose und acht Proxy-Bildraten erneut geprüft; 266 Bilder.
   - V22.5: Acht CFR-Bildraten, 266 Proxy-Bilder; MP4-Metadaten für HEVC/B-Frames/VFR; native Dekodierung weiterhin offen.
   - V22.4: 5 tatsächliche tonlose MP4-Proxys, 152/152 Bilder; 61-s-Quelle 1.464/1.464; 4K-Proxy 90/90, zweimal.
   - V22.3: Zeitstempelbasierte Proxy-Erstellung mit 90/90 Rasterbildern bei zwei 4K-Testläufen; Original bleibt beim Abbruch intakt.
   - V22.2: Original-/Proxy-Zuordnung und 30-Bilder-Originalexport erneut geprüft; automatisch erzeugter unzureichender 4K-Proxy abgewiesen.
   - V22.1: 33 Smart-Preview-Prüfungen einschließlich realer Wiedergabe mit künstlicher Last, Proxy-Vorschau und unverändertem Schnittstand; 22 Präzisionsprüfungen erneut bestanden.
   - V22.0: Echter Videoimport, 22 Präzisionsfälle, 3.000 Clipreferenzen erneut geprüft.
   - V21.9.1: Echter Videoimport, zwei LUT-Quellen, 22 Präzisionsprüfungen, 3.000 Clipreferenzen geprüft.
   - V21.9: Zwei echte WebM-Quellen mit unterschiedlichen LUT-Zuordnungen und Clipwechsel im Export; 22 Präzisionsprüfungen.
   - V21.8: 22 Präzisionsfälle, Mehrspur-Export und echte Medienimporte erneut geprüft.
   - V21.7: 22 Präzisionsprüfungen, 11 Touch-/Branding-Gruppen und 3.000-Clip-Roundtrip bestanden.
   - V21.6.1: Bildraster, magnetisches Trimmen, Übergang/Quellmarker beim Teilen, Undo/Redo, V2/A3-Bearbeitung, realer Mehrspur-Export geprüft.
   - V21.5: Virtualisierung ab >120 Hauptclips; bei mehr als 220 im Fenster verdichtete Canvas-Übersicht, Detailzoom mit 260 px Vorladebereich, vollständige Ansicht manuell wählbar. Sprung zu 1.734 und Scrollen zu 1/1.501/3.000 erfolgreich; Schnittdaten exakt erhalten. Alle Übergangsoptionen bleiben verfügbar.
   - V21.4: Zeitindex liefert 36.000 identische Grenzpositionen bei 3.000 Clips; Timeline-Aufbau mit 100/500/1.000 Clips erfolgreich; Medienlookup pro Renderdurchlauf als Map.
   - Audit V20.58: Neu: Videoimport, Timeline-Berechnung und echte Renderläufe, Workflow-Sprung und Spurwahl; keine vollständige Tool-Matrix.
9. [~] Vollständigkeit des Präzisionsexports

   - V22.41: Render-Regressionen und zusätzliche PTS-Endlichkeitsprüfung; reale neue Bildfolgen und Bewegung offen.
   - V22.40: Wiedereröffnet: V22.39 erzeugt nominell 1171/1171 Bilder bei 30 fps, Nutzer meldet jedoch Ruckeln und historische Bildinhaltsanalyse Wiederholungen. Vollständigkeit schließt die richtige Bildzuordnung ein. V22.40 verbessert Seek-Bereitstellung; echte Bewegung noch offen. PT-02, 04.
   - V22.26: MP4-Ergebnisdiagnose prüft Feldgrenzen innerhalb der Boxen und Null-Zeitskala. Gültige 4K-Referenz weiterhin 30 Frames; tatsächlicher Editor-Export nicht freigegeben.
   - V22.22: Beat-Commit erhält Gesamtdauer bei unterschiedlichen Clip-Raten im VM-Test; kein vollständiger Präzisionsexport.
   - V22.21: Bisherige Raster-/Indexregressionen bestanden, kein neuer vollständiger Export.
   - V22.20: Export-Rasterregressionen erneut bestanden; kein vollständiger Medienexport in V22.20.
   - V22.19: Exportindex folgt derselben Grenzregel wie Vorschau; 9.000 synthetische Positionen und Rasterprüfung, kein neuer vollständiger Export oder Quellbildnachweis.
   - V22.12: Wiederholung des 4K-Index- und VP8-Pakettests; neue externe Demo-Referenz vollständig dekodiert (96 Bilder). Kein echter Editor-Export.
   - V22.8: Präzisionssuite (22 Fälle) und Originalexport (30/30) bestanden. Kein neuer Nachweis für jedes Proxy-Quellbild.
   - V22.7: Smart-Preview-Regression: 30/30 dekodierte Originalbilder, 1280 × 720, kein Proxy im Export.
   - V22.6: Original-only-Export im Smart-Preview-Test mit 30/30 Bildern erneut geprüft.
   - V22.5: Präzisionsexport 30 Bilder, Original-only-Test 30 Bilder, Mehrspur und Musik je 60 Bilder. Proxy-Zeitstempel max. 0,5 ms Rasterabweichung.
   - V22.4: Präzisionsexport 30 Bilder unabhängig dekodiert; Original-only-Export geprüft.
   - V22.3: 30/30 Bilder des Originalexports im direkten Präzisions- und Proxy-Trennungstest dekodiert.
   - V22.2: 30/30 Originalbilder im Proxy-Vergleich und 30/30 im separaten Präzisionsrender; vor letzter Proxy-Cadence-Korrektur.
   - V22.1: 30/30 VP8-Präzisionsbilder im bisherigen direkten Test und 30/30 Original-only-Proxy-Export bei 1280×720. Kein Proxy im finalen Video.
   - V22.0: 30/30 tatsächliche VP8-Bilder; neuer integrierter WebP/VP8-Selbsttest 12/12 FFmpeg-dekodiert. Publishing- und Mehrspurexporte erneut geprüft.
   - V21.9.1: Basisexport 30/30, zwei LUT-Exporte je 30/30 Bilder; Vorschau und Export-Canvas im CPU-Fallback pixelgleich.
   - V21.9: Zwei neue tatsächliche LUT-Exporte mit je 30 Bildern; 30/30 Baseline-Export; zwei alte Looks pixelgleich.
   - V21.8: Drei neue Farb-/Effektexporte mit je 30 Bildern vollständig dekodiert; außerdem 30/30 Einzelclip- und 60/60 Mehrspur- sowie 60/60 Musikexportbilder.
   - V21.7: 30/30 Einzelclipbilder; 300/300 Impulsbilder V21.7, 60/60 Mehrspur und 60/60 Musikexport; 61 weitere Ton-Testbilder dekodiert.
   - V21.6.1: 30/30 VP8-Präzisionsexportbilder, 60/60 Impuls- und 60/60 Mehrspurbilder; keine echte MP4-/WebCodecs-Prüfung.
   - V21.5: Tatsächlich gerenderter WebM-Präzisionsexport nach Stresstest 30/30 Bilder bei 540×960, FFmpeg-Dekodierung ohne Fehler; Publishing-Regression ebenfalls bestanden.
   - V21.4: 4K-Original (3840 px Breite), je zwei VP8-Testexporte pro Version, 540×960 Ausgabe, 30/30 Frames pro Lauf, alle 4 Dateien byteidentisch. Zusätzlich 60/60 Bilder beim A/V-Impulstest.
   - Audit V20.58: Neu: 30/30 VP8, Full-HD-Publishing-Ausgabe 18/18; lokaler Audioexport 61 Videobilder.
10. [x] Audioexport und Dekodierung
   - V22.26: Unabhängige FFV1/PCM-Bild-Ton-Referenz erneut 3×80 ms, Drift 0; kein Editor-A/V-Exportnachweis.
   - V22.25: Audio-QC-Berichts-Export mit Dateiauswahl-Invalidierung im DOM-Testdouble geprüft. Die 80-ms-Opus-Referenz erneut gemessen; kein neuer Editor-Export.
   - V22.24: Vollständiger Sample-Pegel nach Kompressor, RMS, Übersteuerungszählung, nicht anhebende −1-dBFS-Grenze im Offline-Mix; unabhängige WAV-/Opus-Dekodierung mit 80 ms künstlichem Tonversatz korrekt gemessen. Keine neue echte Browser-Exportabnahme.
   - V22.23: Linearer Crossfade der vorhandenen Zusatzspur-Überlappung: 1.001 komplementäre Hüllkurvenwerte; echter Audioexport nicht neu gemessen.
   - V22.22: Gemeinsame Zusatzspur-Blendenformel für Vorschau und Offline-Render; synthetische Signal- und Hüllkurventests, kein echter neuer Export.
   - V22.21: A3/A4 optional zeitlich verschoben, A2-Musik unverändert; Quellgrenzen, Keyframes und Mixerwerte erhalten. AAC-Referenztests wiederholt; keine Live-A/V-Synchronitätsprüfung.
   - V22.20: AAC-Referenz- und bisherige Lag-Teiltests wiederholt; absolute Audio-Zusatzspurdaten im Bearbeitungsmodell unverändert. Kein neuer A/V-Export.
   - V22.12: AAC-Referenzregression erneut bestanden; neue VP8/Opus-Demo extern dekodiert (192.000 PCM-Samples bei 48 kHz). Kein neuer AV-Lag-Exporttest.
   - V22.11: AAC-Referenz extern dekodiert; künstlicher 90-ms-Versatz erkannt, fehlender Impuls abgelehnt. Kein Editor-Audioexport.
   - V22.8: Zwei echte 4K-Proxy-Audioläufe bestanden; 10 ms Restversatz. Negative Audio-Versatzmessung erweitert. Keine neue Mehrspur-Audioregression.
   - V22.7: Vorhandene VP8/Opus-Pakete neu gemuxt, bytegleich zum alten Muxer; 90 Video- und 50 Audiobilder dekodiert. Zwei neue 4K-Proxy-Aufträge mit Ton wurden wegen >40 ms Versatz abgelehnt; Audiopfad offen.
   - V22.6: Mehrspur- und Musikexportregression sowie 13 Audio-/Qualitätsschutzfälle bestanden.
   - V22.5: Mehrspur- und Musikexport je 60 Bilder, Audio-Pegel- und Fade-Nachweis; 13 Proxy-Qualitätsschutzfälle erneut bestanden.
   - V22.4: Zwei 4K-Proxytests mit korrekten Licht-/Tonimpulsen; tonlose MP4s ohne künstliche Audiospur. Mehrspur und Musik erneut getestet.
   - V22.3: Mehrspur- und Musikexport je 60 Bilder; zwei 4K-Proxy-Tonimpulse vollständig, intern 10 ms geschätzter Restversatz. Tonpegel-/Aussetzerprüfung neu.
   - V22.2: Mehrspur- und Musikexport geprüft; erster paralleler Mehrspur-Test mit zu kurzem Audio, isolierte Wiederholung bestanden. Ursache nicht abschließend geklärt.
   - V22.1: Mehrspur- und Musikexport erneut mit FFmpeg dekodiert; keine neue Langzeit-Synchronisationsmessung.
   - V22.0: Mehrspur- und Musikexport je 60 Bilder; vorgesehene Audiofenster/Fade messtechnisch geprüft. Kein neuer Langzeit-AV-Test.
   - V21.9.1: Mehrspur V1/V2/A3 und Hintergrundmusik jeweils 60 Bilder; erwartete Tonabschnitte gemessen. Keine neue lange AV-Synchronisationsserie.
   - V21.9: Mehrspur- und Musikexport je 60 Bilder; RMS-Fade und vorgesehenes Audiofenster erneut geprüft.
   - V21.8: Mehrspur- und Musikexport erneut mit realer Dekodierung; kein neuer AV-Impuls- oder Langzeittest.
   - V21.7: Offline-Mix mit 6 ms Kompressor-Kompensation, 3 ms Kantenrampen, korrigierter Solo/Mute-Logik, PCM-Spitzenbegrenzung und robusterer Opus-Anfangspaketprüfung. 15 neue Funktionstests; fünf reale Impulsexporte je Version: V21.7 5–15 ms, V21.6.1 −23,3 bis +10 ms (ein um ein Bild verschobener Lichtimpuls); frühere 70 ms nicht reproduziert. Native AAC-/MP4- und Langzeitsynchronität offen.
   - V21.6.1: 61 VP8-Bilder mit Opus-Audio, echte A3-Tonspur in Mehrspurexport. Impulsversatz 70 ms (parallel), 10 ms (isoliert); Schwankung offen, keine neue allgemeine Synchronitätsgarantie.
   - V21.5: Audio-Regression: VP8/Opus 720×1280, 61 dekodierte Videobilder; synthetischer A/V-Impulsversatz 10 ms an beiden Messpunkten. Keine allgemeine Gerätegarantie.
   - V21.4: Echter VP8/Opus-Export mit 61 Videobildern und 34 dekodierten Audioblöcken; zweiter Impulstest 60/60 Bilder, zwei Tonimpulse je 10 ms nach Lichtimpuls (5-ms-Audioanalyse, 30 fps). Kein Nachweis aller Gerätekombinationen.
   - V21.3: Eine echte WAV-Datei wurde geladen und nach erneutem Projektöffnen aus simuliertem Cache wieder dekodiert. Kein neuer vollständiger Audio-Exporttest.
   - Audit V20.58: Neu: Audioexport VP8/Opus dekodiert (61 Video-Frames, 34 Audio-Pakete), keine umfassende subjektive/Synchronitätsprüfung.
11. [x] Grundlegender Datenbank-Zugriffsschutz (V20.45)
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 6/6 RLS, anon keine Tabellenrechte, Nichtmitglied sieht keine 6 Tabellen oder Storage-Objekte; privater Bucket.
12. [~] Echtzeitexport unter hoher Belastung — teilweise; V20.47 bietet optionalen WebM-Präzisions-Fallback bei fehlenden oder nicht prüfbaren Bildern. Test: 30/30 nach Neu-Export. Echtzeit selbst weiterhin nicht gelöst.

   - V22.36: Kurzer tatsächlicher Export am Android-Gerät vom Nutzer bestätigt, Hinweistext nicht dokumentiert; kein Last- oder Synchronitätsnachweis.
   - V22.31: Recorder-Finalisierung wird auch bei Fehler im Vorschau-Wrapper versucht; WebM-Fallback stoppt Tracks unabhängig voneinander. Zwei VM-Exportprüfungen, kein echter Export.
   - V22.29: Exportstart während Import oder Wiederherstellung verhindert; Fehler einzelner Track-stop-Aufrufe überspringen weitere Freigaben nicht; Ergebnislink bei Ladefehler entfernt. Tatsächlicher Exportcode im VM-Testdouble geprüft. 
   - V22.28: Tatsächlicher Export-Abschluss im VM-Testdouble: spätes Abbrechen während Diagnose und Namensvergabe verhindert Fertigmeldung.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Keine Verbesserung des Echtzeitpfads belegt; ein Publishing-Test wegen versehentlich falsch benanntem Test-Hook zunächst im falschen Exportpfad, isolierte Wiederholung bestanden.
   - V22.4: Bisheriger Echtzeitmodus bleibt optional; keine neue Echtzeitexport-Leistungsmessung.
   - V22.3: Offline-Proxy getrennt vom Echtzeitmodus; früherer Echtzeit-4K-Proxy war unzureichend, Schutz bleibt aktiv. Kein neuer Nachweis für Echtzeitexport unter Last.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Adaptive Vorschau reagiert während laufender Wiedergabe auf Last. Echtzeit-Export selbst weiterhin nicht beschleunigt/nicht vollständig geprüft; Exportpfad unabhängig.
   - V22.0: Browser prüft deklarierte MediaRecorder-Formate; kein neuer Echtzeit-Lastvergleich.
   - V21.9.1: CPU-Fallback bei Full-HD/4K weiterhin deutlich über Echtzeitbudget; keine Browser-GPU-Messung möglich.
   - V21.9: CPU-LUT ist bei großen Ausgabeformaten Engpass; keine Verbesserung des Echtzeitexports nachgewiesen.
   - V21.8: Keine erneute Echtzeit-/Lastprüfung; frühere Evidenz bleibt.
   - V21.7: Zwei kurze V21.7-Präzisionsexporte unter künstlicher JS-Last; 5/15 ms Impulsversatz. Kein neuer Echtzeit-Exportnachweis.
   - V21.6.1: Präzisionsexporte erneut bestanden; Echtzeit-FPS nicht neu vermessen.
   - V21.5: Unverändert: V21.5 prüft den Präzisionsweg, keine neue Echtzeitexport-Leistungsmessung.
   - V21.4: Echtzeitmodus unter Last nicht neu gemessen; Präzisionsmodus bleibt stabiler Fallback. Native Encoder-Wartefunktion begrenzt.
   - Audit V20.58: Offen: Echtzeit-/Lastmodus nicht erneut gebenchmarkt; Präzisionsfallback aus früheren Tests.
13. [~] Geschwindigkeit des Präzisionsexports — teilweise: V20.57 bei zwei 4K→540×960-Exportläufen je Version im Mittel 8,338 → 7,836 s; alle vier Dateien byteidentisch, 30/30 Bilder. Stichprobe klein; 4K-Dekodierung weiterhin Engpass. WebM-Mux mit 75 MiB synthetischen Videodaten reduzierte zusätzliche ArrayBuffer-Belegung 157,64 → 75,07 MiB. Echtzeit-/Android-Performance weiterhin offen.
   - V22.8: 4K-Proxys 45,56/44,91 s, keine Beschleunigung nachgewiesen.
   - V22.7: Tonloser 4K-Proxy 33,98 s; kein vergleichbarer V22.6-Tonloslauf und damit kein belastbarer Speedup. Spool-Benchmark separat.
   - V22.6: MP4-Index-Benchmark: zusätzliche Prüfschritte; keine nachgewiesene Renderbeschleunigung. Neuer 4K-Test durch Laufzeitlimit abgebrochen.
   - V22.5: MP4-Indexbenchmark: 90 Samples 0,163→0,168 ms, 1.464 Samples 0,601→0,765 ms (Median 30 je Version, Node); kein Dekodier-/Exportbeschleunigungsnachweis.
   - V22.4: Identische 4K-Quelle: V22.3 45,16/44,12 s, V22.4 43,01/43,93 s, keine belastbare Beschleunigung. Neuer sequenzieller Pfad implementiert, echte Hardwaremessung offen.
   - V22.3: 4K-Proxy 3 s in 45,16 bzw. 44,12 s; Qualität statt Geschwindigkeit. Sequenzielle Dekodierung offen.
   - V22.2: 4K-Echtzeit-Proxy-Erstellung ist unter Last unzureichend; keine pauschale Beschleunigung nachgewiesen.
   - V22.1: CPU-LUT-Benchmark mit 360/540/720/1080p (9,9/20,5/37,8/116,3 ms Median), nur Vorschau-relevanter Farbpfad. Kein gemessener Gewinn des vollständigen Präzisionsexports.
   - V22.0: Diagnose misst LUT-Pfad in drei Auflösungen; kein neuer vollständiger Export-Speed-Vergleich.
   - V21.9.1: WebGL2-Pfad implementiert; native ES-Softwaremessung (kein WebGL-Benchmark) 11,8 ms Full-HD, 52,4 ms 4K für Upload/Shader/Readback. CPU-Vergleich ohne nachgewiesenen Geschwindigkeitsgewinn. Gesamtexport nicht beschleunigt nachgewiesen.
   - V21.9: LUT-Testexport 960×540 in 1.022,6 ms; isolierte LUT-Mediane 19,3/76,1/323,6 ms bei 960×540/1080p/4K. Kein Full-HD-/4K-Echtzeitnachweis.
   - V21.8: Farbexport-Laufzeit gemessen (synthetisch 856 ms, echte Aufnahme 1.741 ms, jeweils 1 s); kein kontrollierter Geschwindigkeitsvergleich.
   - V21.7: Keine neue belastbare Geschwindigkeitsmessung; Exportzeiten nicht verglichen.
   - V21.6.1: Audio-/Videoexport bestanden; kein neuer 4K- oder Geschwindigkeitsbenchmark.
   - V21.5: Keine neue 4K-Export-Zeitmessung; Timeline-Aufbau ist nicht Exportgeschwindigkeit. Präzisionsexport und Audio wurden erneut geprüft.
   - V21.4: 15 Messläufe je Version mit je 18.000 Zeitabfragen: Median 78.5 → 1.6 ms (~49.1×) bei 3.000 Clips. 4K-Export im Mittel 9.634 → 10.033 s (2 Läufe je Version), kein belastbarer Export-Geschwindigkeitsgewinn. Bilddaten unverändert.
   - Audit V20.58: Neu: 540x960 kurzer Präzisionslauf und Audiolauf erfolgreich; keine neue belastbare Vergleichsreihe 4K. Vorbenchmarks V20.57 bleiben.
14. [~] Cloud-Speicherreservierung — teilweise: V20.48 RPC und V20.49 live verschärfte Storage-INSERT-Policy, nur regulärer Upload mit aktiver, eigener Pfadreservierung. 12 SQL-Autorisierungsfälle und 8 isolierte Upload-Regressionen bestanden; echte Storage-API und parallele Team-Uploads noch nicht geprüft. Alte Clients bis V20.47 können keine neuen Cloud-Dateien hochladen; lokale Nutzung bleibt möglich. Bereits ausgestellte signierte Upload-URLs können bis zum Ablauf gültig bleiben.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 8 isolierte Upload-Regressionen, privater Bucket 50 MB, Kapazitäts-RPC 27.879.199/950.000.000 Bytes, 0 reserviert. Echter paralleler Storage-API-Lauf offen.
15. [~] Automatische Export-Versionszuordnung — V20.56: unveränderlicher Snapshot am tatsächlichen Exportstart, Abgleich beim Ergebnis, Speicherung und Rücklesen der exakten Revision vor internem Export-Upload; siehe 37. Realer Cloud-Browserlauf und serverseitiger Inhaltsnachweis offen.

   - V22.36: Review zeigt V3 als verknüpften Schnittstand, V1 separat; veraltete V2 beim Publizieren abgewiesen; vollständige Matrix offen.
   - V22.31: Ergebnis-URL wird vor optionaler Nachweisbereinigung gelöst; bei Fehler der Nachweisbereinigung wird die alte Download-UI trotzdem entfernt und der Fehler weitergegeben. Keine echte Export- oder Cloud-Abnahme.
   - V22.28: Verworfener Export erhält keine neue Download-Verknüpfung; Namensvergabe ohne wartende Mehrtab-Sperre.
   - V22.26: Verifizierte Revision beim Publishing bleibt erhalten; zusätzlicher Projekt-/Snapshot-Guard bis Metadateninsert, simulierte Stale-Upload-Fälle bestanden.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Publishing nach Korrektur des Test-Hooks bestanden, Cloud-Upload simuliert.
   - V22.4: Publishing-/Autosave-Regressionen bestanden; Live-Cloud-Browsernachweis offen.
   - V22.3: Publishing-Regression bestanden; keine neue Live-Publikation.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Smart Preview verändert keine Schnittdaten; Publishing-Regression mit veraltetem Export und exakter Revision bestanden. Echte API offen.
   - V22.0: Publishing-Regression: veränderte Timeline blockiert alten Export, bestätigte Version und Konfliktschutz; Upload simuliert.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Publishing-Regression bestanden (simulierte Cloud); Kamera-LUTs im Snapshot, tatsächliche Cloud-LUT-Publikation nicht getestet.
   - V21.8: Publishing mit echtem lokalen Export und simuliertem Cloud-Upload erneut bestanden; neue Gradingwerte sind Teil der Settings.
   - V21.7: Smart Publishing / unveränderte Versionszuordnung mit simuliertem Storage erneut bestanden.
   - V21.6.1: Smart-Publishing-Regression mit real gerendertem Video und simuliertem Storage erneut bestanden.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Publishing-Regression mit exakter Revision und simuliertem Storage-Upload bestanden.
   - Audit V20.58: Neu: Publishing-Test und Fehlertest (Nachweisfehler blockiert nur Teilen); serverseitiger Inhaltsnachweis und echte Cloud-API offen.
16. [~] Vereinheitlichung der Codearchitektur — teilweise V20.57: 63 geordnete Script-Positionen als separate Entwicklerquellen, Manifest und byteidentischer Einzel-HTML-Rebuild. Redundante DOM-Zugriffe und doppelte Snapshot-Serialisierung reduziert; historische Wrapper und globaler Zustand noch nicht vollständig modularisiert.
   - V22.31: 81 geordnete Scriptpositionen (80 inline, 1 extern) als 244 Quelldateiteile mit SHA-256-Manifest; Rekonstruktion ohne Ausgangs-HTML byteidentisch. Statisches explizites window-Inventar, vier bekannte stopPreview-Wrapper und Fehlerisolierung. Keine vollständige Modularisierung der historischen Wrapper, globalen Zustände und Closure-Abhängigkeiten; bleibt teilweise offen.
   - V22.30: Wiederverwendung des bereits geparsten Sample-Entry und der Codec-Konfiguration, begrenzte binäre Suche für mdat-Bereiche; isolierter Entwicklerkern mit Manifest und byteidentischem Einzel-HTML-Rebuild. Globale Architektur bleibt unverändert; Abschluss weiterhin offen.
   - V22.25: Legacy-Detektor bleibt für reproduzierbare Regressionen erhalten; Rangfunktion getrennt, auf maximal drei Oktav-Kandidaten und 80 Phasenproben begrenzt.
   - V22.24: Gemeinsame Blendkurve für Preview und Offline-Mix, gemeinsame Hilfsfunktion für halbe/doppelte Tempo-Alternativen und unabhängiges Audio-QC-Modul; kein vollständiger Architekturumbau.
   - V22.23: Separater, prüfbarer Rhythmus-/Crossfade-Kern in bestehende Module integriert.
   - V22.22: Reiner Beat-/Fade-Kern ergänzt, bestehende Engine-Anschlüsse gezielt verändert.
   - V22.21: Reiner Ripple-Planer getrennt von Commit; gezielter Zusatzspur-Setter ändert nur Startwerte. Daten-/Konfliktprüfung vor Commit.
   - V22.20: Gemeinsame planende Kernfunktionen für Schnittbereich, Teilung und Tempo; Marker-Suche mit einmaligem Positionsindex statt wiederholter Offsetberechnung.
   - V22.8: Separater Checkpoint-Speicher, native Opus-Option und Cursor-Metadatenzugriff hinzugefügt; bestehende Architektur beibehalten.
   - V22.7: Segment-Spool und Cluster-Mux separat; bestehender normaler Exportpfad unverändert.
   - V22.6: MP4-Boxbudget, eindeutige kritische Kinder, Grenzen pro Box, Paketüberlappungsprüfung und separates Segmentplan-API.
   - V22.5: MP4-Metadatenanalyse von nativer Decoder-Eignung getrennt; keine vollständige Modularisierung.
   - V22.4: Separater bounded MP4-Sampleindex und sequenzieller Decoder; Fallback in bestehender Offline-Engine, kein kompletter Modularisierungsumbau.
   - V22.3: Offline-Proxy nutzt bestehenden VP8/WebM-Mux und separaten Canvas/Audio-Durchlauf ohne globale Export-Recorder-Mutation.
   - V22.2: Gemeinsame Metadatenvalidierung für manuelle und automatisch erzeugte Proxys; bestehende SHA-256-Implementierung wiederverwendet.
   - V22.1: Vorschau-Automatik in vorhandener Performance-Closure integriert; reine Entscheidungsfunktion getrennt, kein zweiter Medien-/Exportpfad. Vollständige Modularisierung offen.
   - V22.0: Diagnose als separater Script-Baustein und reproduzierbarer Patch; kein vollständiger Modulumbau.
   - V21.9.1: WebGL-Farbpfad in bestehende LUT-Verarbeitung integriert; CPU-Referenz und Einstellungen unverändert. Kein vollständiger Modulumbau.
   - V21.9: Neue klar abgegrenzte Kamera-Farb-Engine, kein vollständiger modularer Umbau.
   - V21.8: Gezielte Änderung an bestehender Grading- und Effektlogik, LUT-Neuberechnung bei identischem Zustand vermieden. Keine neue Modulmigration.
   - V21.7: Gemeinsamer Offline-Mix für WebM/MP4 verbessert; kein vollständiger Architekturumbau.
   - V21.6.1: Sichtbare Versionslabels vereinheitlicht (Titel, Kopf, Hauptfooter, Timeline, Einführung); keine neue Modularchitektur.
   - V21.5: Redundanten ausgeblendeten Hauptclip-DOM bei >120 Clips vermieden, lineare statt wiederholte Offset-Berechnung für Übergangsoptionen, direkte Filmstreifen-Aktualisierung. Kein vollständiger Modulumbau.
   - V21.4: Gemeinsame Encoder-Flush-Funktion für VP8, AVC und AAC ersetzt getrennte Wartepfade; exportlokaler Zeitindex, Medien-Map und DocumentFragment. Vollständige Modularisierung offen.
   - Audit V20.58: Neu: deterministischer Rebuild byteidentisch, 63 Script-Positionen; Legacy-Wrapper und modulare Entkopplung offen.
17. [~] Nativer WebCodecs- und MP4-Export — teilweise: tatsächlicher Android-MP4-Export vom Nutzer bestätigt; WebCodecs und vollständige Geräte-/Codec-Matrix offen.
   - V22.8: Native Opus-WebCodecs-Option nur mit simuliertem Encoder geprüft; echte WebCodecs- und MP4-Freigabe offen.
   - V22.7: Keine echte WebCodecs-Dekodierung; Zeitstempelmodus geprüft.
   - V22.6: HEVC-Konfiguration unabhängig von linearer Sequenzeignung auswertbar; keine echte native Dekodierung.
   - V22.5: AVC-/HEVC-Konfiguration und 36 Index-/Diagnosefälle; WebCodecs nicht verfügbar. Keine reale native HEVC-Dekodierung.
   - V22.4: AVC WebCodecs sequenziell implementiert; 3 simulierte Decoderfälle, 25 kombinierte Index-/Decoderfälle, kein natives VideoDecoder-API im Testbrowser. Nativer MP4-Export weiterhin offen.
   - V22.3: Native MP4-Diagnose meldet Einschränkung korrekt; VP8-WebP/Opus-Fallback in realem Browser geprüft, kein nativer MP4-Nachweis.
   - V22.2: Encoder-Regression bestanden; kein neuer echter nativer MP4-Nachweis.
   - V22.1: Optionaler synthetischer nativer H.264/AAC-Selbsttest implementiert; 7 simulierte Encoder-/Fehlerfälle bestanden, MP4-Probe nutzt korrekte Ausgabeabmessungen. Reale native API in Testumgebung nicht verfügbar.
   - V22.0: Deklarierte VP8/H.264/AAC-Konfigurationen und bei Verfügbarkeit aktuelle MP4-Konfiguration; echte native API fehlt in Testbrowser. Integrierter tatsächlicher WebM-Test, kein MP4-Nachweis.
   - V21.9.1: Encoder-/Index-Regression erneut bestanden, kein sicherer WebCodecs-Kontext / native MP4- oder HDR-GPU-Validierung.
   - V21.9: Acht simulierte Encoder-/Index-Prüfungen; native WebCodecs nicht verfügbar. HDR/10-Bit-Export nicht implementiert.
   - V21.8: VP8/WebM tatsächlich dekodiert; native Encoder weiterhin nicht verfügbar, 8 simulierte Encoder-/Indexfälle bestanden.
   - V21.7: Acht simulierte Encoder-/Indexfälle bestanden; echte VP8/Opus-Exporte. H.264/AAC nicht nativ getestet; gemeinsamer Offline-Mix wird auch vom MP4-Pfad verwendet.
   - V21.6.1: 8 isolierte Encoder-/Indexprüfungen; VP8/Opus real dekodiert; nativer Encoder im nicht sicheren Kontext nicht verfügbar.
   - V21.5: Acht simulierte Encoder-/Indexfälle bestanden, native WebCodecs-Ausführung weiterhin nicht nachgewiesen.
   - V21.4: Abort-/Timeout-/Fehlerprüfung für gemeinsame Encoder-Wartefunktion mit Testdoubles bestanden (6 Fälle), exakte VP8-Zeitstempelvalidierung und Speichergrenzen vor Kopieren nativer Chunks. Tatsächlicher WebCodecs-Pfad weiterhin nicht verfügbar (unsicherer Kontext).
   - Audit V20.58: Offen: Chromium-Test ist kein sicherer Kontext, VideoEncoder nicht verfügbar. Echte Android-MP4-Datei aus früherem Nutzertest.
18. [ ] Mehrbenutzerbetrieb (Dennis, Aphi, Lena)
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Blocker: aktuell nur 1 reales Mitglied; keine zwei angemeldeten Teamkonten getestet.
19. [~] Langzeit- und Arbeitsspeichertests — teilweise V20.57: synthetischer Mux-ArrayBuffer-Vergleich (−52,4 % zusätzlich nach Mux), echte Timeline mit 100/500/1000 Clips, Zeitberechnung 3.000 Clips. Langzeitlecks und Gesamt-/Spitzen-RAM auf realen Geräten offen.
   - V22.31: Musikknotenreferenz vor stop/disconnect gelöst; beide Aufrufe isoliert. Wiederholte Freigabe und Fehler-Injektion im VM-Testdouble. Keine Browser-Langzeit-/RAM-Abnahme.
   - V22.22: Beat-Raster auf 8.000 Punkte/1.000 Schleifen und Vorschläge auf 200 pro Durchgang begrenzt; kein neuer RAM-Benchmark.
   - V22.21: Kapazitätstest 640 Zusatzelemente (40 Zusatzclips, 500 Untertitel, 100 Marker); keine Zeit-/Speichermessung am Gerät.
   - V22.18: Verwendungsindex in einem Durchlauf, Aktualisierung aus Timeline/Lock höchstens einmal pro geplantem Animationsframe; 3.000 Referenzen geprüft, keine reale RAM-/FPS-Messung.
   - V22.8: Ein persistenter 96-MiB-Checkpoint-Slot; Cursor statt getAll im Cache bei unterstützter IDB. Kein Browser-RAM-Vergleich.
   - V22.7: Synthetischer 75-MiB-Payload: 19 Blob-Segmente; maximal 3,875 MiB nicht abgeschlossener Puffer, größter Cluster 3,7503 MiB. Node-Einzelmessung nach GC: ArrayBuffers nach Mux 150,008 MiB alt vs. 75,130 MiB neu (RSS-Zuwachs 152,75 vs. 99 MiB). Kein gemessener Browser-Gesamt-RAM, keine echte Streaming-Dateiausgabe. 61-s-Render-Wiederaufnahme erfolgreich, kein Gesamt-RAM-Messwert.
   - V22.6: Begrenzte Box-/Sample-/Codec-Konfigurationsgrößen; selektive Cache-Löschung; Gesamt-RAM nicht gemessen.
   - V22.5: Metadaten auf 24.000 Samples begrenzt; alte und neue Cache-Profile teilen 500 MiB Anwendungsbudget, keine neue Gesamt-RAM-Messung.
   - V22.4: 61 s tatsächliche tonlose 640×480-Quelle: 1.464 Bilder, 36,38 s inkl. Datenübertragung und FFprobe. Speichergrenzen/auflösungsabhängige Warteschlange implementiert; Gesamt-RAM, mehrstündige Last und reale Geräte offen.
   - V22.3: Eine aktive Proxy-Warteschlange; 1.800 Rasterbilder, 128 MiB Quelle, 96 MiB kodierte Nutzdaten, 32 MiB dekodierter Ton, 100 MiB Proxy-Grenze. Keine Gesamt-RAM-Messung, lange Clips offen.
   - V22.2: Blockweise Hashprüfung mit 1 MiB Eingabeblöcken; 500 MiB Proxy-Budget und 100 MiB je Proxy. Keine Gesamt-RAM-Messung.
   - V22.1: Vorschau-Pixelbudget 360p vs 1080p rechnerisch −88,9 %; 4 Auflösungen im CPU-LUT-Vergleich. Kein gemessener Gesamt-RAM, Energie- oder Langzeitnachweis.
   - V22.0: Opt-in 4K-Benchmark, drei Messungen je Auflösung, geschätzte zwei Grafikpuffer + LUT, Freigabe temporärer Canvases; kein Gesamt-RAM-/Mehrstundentest.
   - V21.9.1: CDP-Speichermessung nach GC im CPU-Fallback bei 960×540, FHD und 4K; kein anhaltender Anstieg der ArrayBuffer-Backing-Storage in kurzer Serie. WebGL-Puffer: rechnerisch 2 RGBA-Bildpuffer plus eine LUT, ca. 63,4 MiB bei 4K (ohne Treiber/Canvas-Kopien). Kein realer GPU-/Gesamt-RAM- oder Langzeitnachweis.
   - V21.9: LUT-CPU-Mikrobenchmark bis 4K, Zwischen-Canvas plus ImageData; keine RAM-/Langzeitmessung.
   - V21.8: Keine neue RAM-/Langzeitmessung; kleine Histogrammanalyse auf 160 px Breite, LUT-Updates nur bei geändertem Zustand.
   - V21.7: PCM-Kompensation erzeugt einen zusätzlichen Ausgabepuffer; kein neuer Gesamt-RAM- oder Langzeitnachweis.
   - V21.6.1: 100/500/1.000 Clipreferenzen im Audio-Stresstest und 3.000 Clip-Roundtrip; keine neue RAM- oder Langzeitmessung.
   - V21.5: Bei 3.000 Clips in der Gesamtansicht median 837,9→79,1 ms, Timeline-Nachfahren 27.135→138; JS-Heap nach GC 8,26→5,88 MiB und Chromium-Embedder-Heap 87,03→10,87 MiB (keine Gesamt-RAM-Messung). 30-s-Stress mit 136 Scrollzyklen, max. 12 Hauptclip-DOM-Knoten. JS-Heap nach GC 7,75→7,61 MiB; Embedder-Heap 27,70→28,11 MiB. Mehrstündiger Test, viele einzigartige Quellen und echter Geräte-RAM weiter offen.
   - V21.4: 96-MiB-Grenze umfasst jetzt Audio- und Videonutzdaten gemeinsam; native Rückrufe prüfen vor Kopie, stoppen bei Fehler. Kein neuer Peak-RAM-Nachweis. Sichtbare Timeline-Aufbauzeit 34,9/133,1/249,3 ms für 100/500/1.000 Clips (Einzelmessung unter paralleler Testlast, keine belastbare Vergleichsmessung).
   - V21.3: Inhaltsbasierte Speicherung: identische Dateien einmal, Altdatei-Dubletten nach Bestätigung zusammenführen; Referenzschlüssel bleiben erhalten. Simulierter Rollback bei Schreibfehler erfolgreich; keine automatische Entfernung einzigartiger Dateien. Hashaufwand auf echten Geräten offen.
   - V21.2: Begrenzter Mediencache 256 MiB / 100 MiB je Datei; keine Messung des RAM-Gesamtverbrauchs oder Langzeitstabilität.
   - Audit V20.58: Neu: Timeline 100/500/1000 Clips 32,9/117,4/235,6 ms in Einzelmessungen. Langzeit-/Spitzen-RAM und 4K-Gerätetest offen.
20. [~] Dauerhafte Browserspeicherung

   - V22.36: Neustart ohne automatische Wiederherstellung und erneuter Download berichtet. content://-Zugriff aus Screenshot; dauerhafte URL nicht durch HTML allein garantierbar. Direktes Öffnen der letzten lokalen Sicherung, Team-Version und Projektdatei ergänzt; Retest offen.
   - V22.29: Autosave und StartFresh erkennen auch Text-, Musik-, Marker- und Zusatzspur-only-Projekte; leere Sitzung überschreibt Primärsicherung weiterhin nicht. Browserpersistenz bleibt offen. 
   - V22.28: Persistenz-Rückleseprüfung auch für unveränderten Schnittstand, Fehler bei Archivierung oder zwischenzeitlicher Änderung blockiert Schreibvorgang; Caption-only-Stand speicherbar, leere Sitzung bleibt geschützt.
   - V22.26: Weitere Projektöffnungen mit vorhandener Web-Locks-Sperre abgesichert; echter persistenter Mehrtab-Test weiterhin offen.
   - V22.15: Explizit gespeicherter Abnahmebericht in separatem localStorage-Schlüssel; verifizierter Import, Speicherfehler und Änderungskonflikte im Testdouble geprüft. Echter Neustart offen.
   - V22.14: Manuelle Prüfstation Browserneustart; echte Dauerpersistenz weiterhin nicht nachgewiesen.
   - V22.12: Diagnoseberichte unterscheiden ersten Marker, vorherige Seite und nicht ausgeführte Prüfungen; echte Persistenz durch Administratorsperre offen.
   - V22.8: Opt-in-Zwischenstände per IDB mit Revision und Segment-Hashes implementiert; echter IDB-Zugriff in Testumgebung verweigert.
   - V22.7: Checkpoint in derselben JS-Sitzung, maximal ein Auftrag; reale Persistenz nicht nachgewiesen. Cache-Änderungsmeldungen simuliert.
   - V22.6: 22 Cache- und 18 Diagnose-/Bedienprüfungen, IndexedDB simuliert; echte Persistenz offen.
   - V22.5: Versionierter Cache Schema 3 mit Profil-/Engine-Schlüssel, 22 Cache- und 12 Profilprüfungen mit Testdouble; ältere Einträge bleiben unangetastet, aber werden nicht automatisch verwendet. Echter Neustart offen.
   - V22.4: Cache-Regression 21 Fälle; unveränderte Cache-IDs, echte IndexedDB-Sitzungsprüfung offen.
   - V22.3: 21 Cache-/Bedienprüfungen mit simulierter IndexedDB; QC-Metadaten zusätzlich gespeichert; echte Persistenz offen.
   - V22.2: Vollständige Original- und Proxy-Hashes, atomare Budgetprüfung, simulierte Cache-Rückkehr und Quota-Fehler geprüft. Echter IndexedDB-Neustart weiterhin offen.
   - V22.1: Bestehende Einstellungen-Migration mit simuliertem localStorage geprüft; echter IndexedDB-Neustart weiterhin blockiert. Proxy-Cache nutzt weiterhin Teilfingerabdruck und benötigt vollständige Inhaltsidentität.
   - V22.0: Separater IndexedDB-Testmarker mit echtem Test-WebM, Snapshot, SHA-256, Wiederlesen/Dekodierung, frühere Seiteninstanz, gezielter Reset. 13 Testdouble-Prüfungen; Browser-IDB in dieser Umgebung gesperrt.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: LUT-Daten im Schnitt-Snapshot eingebettet; keine echte IndexedDB-Sitzungsprüfung.
   - V21.8: Keine neue echte IndexedDB-Sitzungsprüfung.
   - V21.7: Keine neue echte IndexedDB-Sitzungsprüfung; Musikimport/-verarbeitung lokal geprüft.
   - V21.6.1: Projektwiederherstellung erneut mit simuliertem Speicher; echte Sitzungspersistenz weiterhin offen.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.3: Browser-Origin-Speicherquote und Persistenzstatus werden über StorageManager abgefragt, wenn unterstützt; 256 MiB internes Budget bleibt. Hintergrundmusik bis 50 MiB, lokale Quelldateien bis 100 MiB. Echter IndexedDB-Neustarttest weiterhin offen.
   - V21.2: IndexedDB-Implementierung, automatisches Zwischenspeichern lokaler importierter Video-/Audiospurdateien, Größenbudget, manuelles Leeren mit Bestätigung, persist()-Anfrage, Wiederherstellung mit Medienvalidierung. 13 gezielte Testfälle mit simuliertem IndexedDB; tatsächliche Browser-Neustartprüfung durch ERR_BLOCKED_BY_ADMINISTRATOR verhindert. Separate Hintergrundmusik und Cloud-Originale nicht im Offline-Cache. Punkt bleibt offen.
   - V21.1: Vor lokaler Sicherung Schnittdaten validieren, nach Schreiben Rücklesen; nicht bestätigtes Schreiben bleibt erneut versuchbar. Browser-Persistenz über reale Sitzungen weiterhin offen; keine Mediendateien im lokalen Schnittstand.
   - Audit V20.58: Offen: Test verwendet simulierten Browser-Speicher; echte Persistenz über Sitzungen nicht geprüft.
21. [~] Erweiterte Authentifizierungssicherheit
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: RLS und anonymer Zugriff geprüft; Passwort-Leak-Schutz deaktiviert (WARN), Login-/Sitzungstests offen.
22. [~] Geräte- und Browserkompatibilität — teilweise: Android-Screenshots und MP4-Datei, lokaler Chromium-Test; weitere reale Geräte offen.

   - V22.36: Physischer Android-Gerätetest V22.32 durch Nutzer; nur ein Gerät, Browser/OS-Version nicht vollständig dokumentiert.
   - V22.25: Browsernavigation beider HTML-Dateien erneut durch ERR_BLOCKED_BY_ADMINISTRATOR verhindert. 360 statische IDs erhalten, keine Live-Layout- oder Gerätefreigabe.
   - V22.24: Aktuelle Editor- und Demo-Browsernavigation versucht; ERR_BLOCKED_BY_ADMINISTRATOR. Keine Geräte-/Codec-Freigabe.
   - V22.23: Chromium-Start erneut administrativ blockiert; Metronom und UI auf echten Geräten ausstehend.
   - V22.22: Chromium-Navigation zu beiden HTML-Dateien weiterhin administrativ blockiert.
   - V22.21: Chromium zu beiden Dateien weiterhin ERR_BLOCKED_BY_ADMINISTRATOR; keine Gerätefreigabe.
   - V22.20: Chromium-Navigation zu beiden HTML-Dateien weiterhin administrativ blockiert; Gerätefreigabe offen.
   - V22.17: Chromium-Navigation für Editor und Demo erneut administrativ blockiert; Gerätefreigabe offen.
   - V22.15: Erneuter Chromium-Navigationsversuch blockiert; Geräteprüfung weiterhin offen.
   - V22.14: Geführte Gerätebedienungs- und Offline-Prüfstation, acht DOM-Testdouble-Tests; echter Chromium-Test blockiert.
   - V22.12: Optional 7–9 Prüfgruppen, eindeutige Abbruchstatus, lokale Berichtprüfung. Echter Browser-/Android-/Windows-Lauf weiterhin offen.
   - V22.8: HEVC-SPS-Farben gelesen; native Opus-Schnittstelle im Testbrowser nicht verfügbar.
   - V22.7: Lokaler Chromium, keine echten Geräte-/Hardwaretests.
   - V22.6: Diagnose ohne Import einschließlich HEVC, VFR und fragmentierter MP4; keine Hardwarefreigabe.
   - V22.5: HEVC-Konfiguration, acht CFR-Raten und native Konfigurationsdiagnose; Geräteprüfung weiterhin offen.
   - V22.4: Chromium-Fallback, fünf Bildraten, 24 Layoutfälle; WebCodecs im Testbrowser fehlt, reale Geräteprüfung offen.
   - V22.3: 33 Smart-Preview-Prüfungen, 24 Layoutkombinationen. Keine echte Smartphone- oder native Codec-Freigabe.
   - V22.2: Desktop-Hit-Test bei geöffneter Live-Vorschau sowie mobile Breite geprüft; physische Geräte offen.
   - V22.1: Geräte-Diagnose um optionalen nativen MP4-Test erweitert; korrekte Ausgabeauflösung verifiziert mit simulierten Codec-APIs. Reale Android-/GPU-/MP4-Prüfungen offen.
   - V22.0: Diagnosezentrum implementiert: sieben Gruppen, Browserkontext, Codec- und Speicherabfragen, GPU/CPU-Test, Export, Wiederherstellung, Bericht; sechs Dialoggrößen. Echter Gerätebericht ausstehend.
   - V21.9.1: WebGL2-Kontexterstellung im Browser nicht möglich; native llvmpipe-Shader-Tests erfolgreich, physische GPU- und Geräteprüfung offen.
   - V21.9: MP4/MOV-Farbmetadaten (colr) aus drei synthetischen Testdateien erkannt. Keine echten DJI-HEVC/HLG- oder Geräteprüfungen.
   - V21.8: Chromium mit emuliertem 390-px-Viewport; echte Geräte-, HDR- und native Codec-Prüfung offen.
   - V21.7: Chromium mit emuliertem Touch und 24 Layoutkombinationen geprüft; reale Geräte und native Encoder offen.
   - V21.6.1: Touch über Chromium-CDP, sechs Viewports, 24 Layoutkombinationen; keine echten neuen Android-/Safari-/WebCodecs-Tests.
   - V21.5: Desktop 1400×900, mobile 390×844 und UI-Testgrößen geprüft; Android-Hardware und native APIs offen.
   - V21.4: Realer Android-/Safari-/Firefox-Test weiterhin offen, lokaler Chromium mit sicherem WebCodecs-Kontext nicht verfügbar.
   - V21.3: SHA-256 in Blöcken auch ohne crypto.subtle; Testvektoren inkl. Blockgrenzen und Mehrblockdateien stimmen mit Python überein. Native Browser- und Android-Tests offen.
   - V21.2: 24 Layout-Kombinationen erneut geprüft. Android content:// und geräte-/originübergreifende Persistenz noch nicht verifiziert.
   - Audit V20.58: Neu: Chromium-Viewport-Tests; kein neuer physischer Android-/iOS-/Safari-/Firefox-Test.
23. [~] Entwicklungswerkzeuge vollständig installieren — V20.57: Python Playwright 1.57.0 und globales TS 5.8.3 nutzbar, 2/6. Node 22 und FFmpeg vorhanden. npm ls meldet lokale DevDependencies fehlend; registry-DNS weiterhin nicht auflösbar. Vitest, ESLint, Prettier, Lighthouse und Node Playwright nicht ausgeführt; kein verifiziertes Lockfile.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Node, Python/Playwright, Chromium und FFmpeg eingesetzt. Keine Neuinstallation weiterer npm-Pakete.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Node, FFmpeg, Python-Playwright, globales TS bestätigt; tsc Smoke erfolgreich, npm ls fehlende Pakete, DNS Exit 2.
24. [ ] Privates GitHub-Repository einrichten — Connector verbunden, kein zugängliches Repository
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Offen: kein privates Repo angelegt oder in diesem Audit erneut geprüft.
25. [~] Automatisierte Testpipeline — CI-Konfiguration lokal vorbereitet, V20.57 Entwicklerpaket mit aktuellem Titeltest, deterministischem Build und lokalem Regressionsrunner; GitHub-CI nicht ausgeführt.

   - V22.36: 27 neue mobile Teilprüfungen, 303 gezielte Regressionen in 15 Gruppen, 82 Syntaxprüfungen; kein CI-Lauf.
   - V22.31: 608 historische PASS und 32/32 Abschlussmeldung im lokalen Log (äußeres Tool-Zeitlimit, Exit nicht bestätigt), 12 neue Node- und 8 Build-Prüfungen in separater Architekturgruppe 2/2 mit Exit 0. Selektierbare Prüfgruppen, externe CI offen.
   - V22.29: 28/28 lokale Prüfaufrufe und 492/492 Node-Teilprüfungen, externe CI weiterhin offen. 
   - V22.28: Runner 25/25 Aufrufe, 468 Node-Teilprüfungen, 81 Syntaxprüfungen; externe CI offen.
   - V22.26: Reproduzierbarer lokaler Runner mit 22 Aufrufen vollständig ausgeführt; externe CI bleibt offen.
   - V22.22: Versionsgebundene Regressionstestadapter aktualisiert; 293/293 wiederholte Teilprüfungen.
   - V22.21: 264 wiederholte und 29 neue Teiltests, inkl. fünf Commit-/Historienintegrationstests mit Testdoubles. Reproduzierbares Paket; kein CI-Lauf.
   - V22.20: 236 erreichbare Regressionen und 28 neue Teiltests im reproduzierbaren Paket, Versionsreferenzen angepasst.
   - V22.19: Prüfpaket mit 32 neuen und 204 wiederholten Teilprüfungen; fehlende Referenzabhängigkeiten des früheren Pakets ergänzt; keine externe CI.
   - V22.18: Prüfpaket mit reproduzierbaren Node-/Python-/FFmpeg-Tests fortgeführt; keine externe CI ausgeführt.
   - V22.12: Reproduzierbares Prüfpaket mit Node-Tests, Referenzmaterial und Playwright-Skript. Keine CI-Ausführung.
   - V22.8: Testskripte, Protokolle und Fixtures ergänzt; vier allgemeine Regressionen erfolgreich, Wiederaufnahmedeterminismus nicht vollständig bestanden.
   - V22.7: Neue Spool-, Farb-, Wiederaufnahme-, 4K- und Cache-Tests in Paket aufgenommen; keine neue CI-Ausführung.
   - V22.6: Deterministischer Mutationskorpus, Referenztest und reproduzierbare Prüfsuite erweitert.
   - V22.5: Neue reproduzierbare Index-, Zeitstempel- und Profiltests samt Protokollen; CI nicht ausgeführt.
   - V22.4: 12 Regressionsskripte plus neue Index-, Qualitäts- und Dateitests; CI nicht ausgeführt.
   - V22.3: 12 Regressionstestskripte, zusätzliche Offline- und Energieprüfungen im Prüfpaket; keine externe CI ausgeführt.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: 12 Regressionstestskripte auf finaler HTML, 3 neue Testskripte + Proxydiagnose in Prüfpaket; noch kein echter CI-Lauf. Separater Auto-Proxy-Test erfolgreich.
   - V22.0: Lokaler Runner und Diagnoseskripte im Prüfpaket; kein GitHub-CI-Lauf.
   - V21.9.1: 12 Regressionstestskripte, Farbsuite und Fallback-Prüfungen auf finaler Datei lokal bestanden; CI nicht ausgeführt.
   - V21.9: 12 wiederverwendete Regressionstestskripte und neue Farbsuite im Prüfpaket; kein echter CI-Lauf.
   - V21.8: Neue reproduzierbare Testskripte und Ergebnisprotokolle im Paket; kein neuer CI-Livebetrieb.
   - V21.7: Lokaler Runner und Vergleichs-/Audio-Tests im Prüfpaket; kein echter CI-Lauf.
   - V21.6.1: 14 Skripte/Prüfabläufe im lokalen Prüfpaket dokumentiert; CI nicht ausgeführt.
   - V21.5: Ausführbare Benchmark-, Stress-, Roundtrip- und Regressionstestskripte im Prüfpaket; kein echter CI-Lauf.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: lokaler Runner 13 Wiederholungsskripte plus 1 neuer Fehlertest; kein GitHub-CI-Lauf.
26. [~] Automatische Qualitätskontrolle — V20.57 62 Syntaxprüfungen, TS-Smoke, sechs Regressionsläufe, Audio-/Stress- und Performance-Tests lokal erfolgreich. Vollständiger npm-Workflow, produktive Cloud-API und Geräte-Matrix offen.

   - V22.36: 1.500 deterministische Kollisionsvarianten, Touch-Zeitsteuerung und A2-Adapter geprüft; kein neuer unabhängig vermessener Editor-Export.
   - V22.31: Acht Build-Integritätsprüfungen; manipulierte, fehlende und vertauschte Teile abgelehnt. Historische unabhängige A/V- und Demux-Prüfungen erneut protokolliert. Keine Produktionsfreigabe.
   - V22.29: Unabhängige MP4-Positiv-/Negativkontrolle erneut ausgeführt; 8 Farbvarianten unabhängig dekodiert und FFprobe-Rohbitstreamvergleich. Kein echter Editor-Export. 
   - V22.28: Unabhängige MP4-Referenz und Negativkontrolle mit zusätzlichem Tonversatz; 180 Frames und Kadenz geprüft; kein Editor-Export.
   - V22.26: 25 neue und 405 wiederholte Teilprüfungen; zusätzliche MP4-Grenzprüfungen; keine vollständige Freigabe.
   - V22.25: Unabhängige 90/140/174-BPM-Referenzen mit F1 1,0; neue Heuristik getrennt von probabilistischer Konfidenz; exportierbarer lokaler Audio-QC-Bericht.
   - V22.24: Pegelanalyse, Audio-zu-Audio-Vergleich (±250 ms, 5-ms-Raster, unklare Signale nicht freigeben) und unabhängige Beat-Referenzwertung. Audio-/Video- und True-Peak-Nachweis offen.
   - V22.23: 355 gezielte Teilprüfungen sowie Syntax- und Demo-Decodierprüfung.
   - V22.22: 34 neue Teilprüfungen: Beat-Raster, Impulsanalyse, Markerschutz, Fade-Presets, Commit und tatsächliche Historienintegration im VM-Testdouble.
   - V22.21: Zusatzelemente außerhalb der neuen Projektdauer werden in der Vorschau gezählt; ausgewählte Konfliktspuren blockieren die Übernahme. Validierung und Rollback getestet.
   - V22.20: 264 gezielte Teilprüfungen; 267/267 bestehende statische IDs, keine Duplikate; keine Aussage über vollständige Abdeckung.
   - V22.19: 236 gezielte Teilprüfungen bestanden; keine vollständige Funktionsabdeckung oder neue Freigabe.
   - V22.18: 204 gezielte Teilprüfungen bestanden, vollständige Gerätefreigabe offen.
   - V22.16: 137 Regressionen plus 20 neue DOM-/Logikprüfungen bestanden; keine vollständige Browserabnahme.
   - V22.12: SHA-256-Berichtsumschlag, begrenzte Eingabegröße und Schema-/Statusprüfung; keine digitale Signatur oder Echtheitsgarantie.
   - V22.11: Fehlende Audioimpulse im letzten Teilfenster werden geprüft; fünf Ereignis-Lebenszyklusfälle bestanden.
   - V22.8: Audio- und Checkpoint-Schutz geprüft; Einzelbildabweichung als Freigabeblocker für Framegenauigkeit dokumentiert (73).
   - V22.7: 25 gezielte Engine-Fälle, neun Wiederaufnahmefälle, 25 Cache-Fälle, 18 Diagnosefälle, 13 QC-Fälle, 27 Bildratenfälle, 33 Smart-Preview-Fälle, 36 Index- und 19 Robustheitsfälle inkl. 300 Mutationen. Zwei 4K-Audiotest-Fehlschläge offengelegt. Acht zusätzliche Langzeit-/Wiederaufnahmeprüfungen.
   - V22.6: 69 Syntaxblöcke, 36 Indexfälle, 19 neue Robustheitsfälle inkl. 300 Mutationen, 18 Diagnosefälle; zwölf Regressionen vor letzter Detailkorrektur.
   - V22.5: 69 Syntax, 36 Index-/Diagnose, 27 Bildraten-, 22 Cache-, 12 Profil-, 13 Qualitätsschutzprüfungen und 12 allgemeine Regressionsskripte nach Wiederholung; realer Geräte-/Cloud-Nachweis offen.
   - V22.4: 69 Syntax, 25 Index-/Decoderprüfungen, 18 Bildraten-/Browserprüfungen, 13 QC-, 6 automatische Proxy-, 21 Cache-, 33 Smart-Preview-Fälle; 61-s-Render und zwei 4K-Läufe.
   - V22.3: 13 neue Schutzprüfungen, 2 unabhängige 4K-Exporte und 90/90 Zeitstempel je Lauf; 5 Stichproben im Editor, unabhängiger Vergleich aller 90 Bilder im ersten Lauf.
   - V22.2: 21 Cache-/Bedienprüfungen, 6 automatische Proxy-Tests nach letztem Qualitätsgate, 33 Smart-Preview-Fälle vor letzter Korrektur, 12 Regressionsskripte nach Wiederholung; 4K-Schutztest.
   - V22.1: 48 neue gezielte Prüfungen (33 Browser, 8 Benchmark/Kompatibilität, 7 simulierte native Encoder) und 12 Regressionstestskripte. Native, Cloud und Persistenz nicht abschließend geprüft. Zusätzlich 6 Proxy-Erstellungsprüfungen.
   - V22.0: Integrierter Geräte-Selbsttest mit klaren OK/Eingeschränkt/Fehler-Zuständen, Abbruch, lokalem Bericht und FFmpeg-Nachweis; 24+13 neue Prüfungen. Hardware/CI offen.
   - V21.9.1: 40 Farb-, 9 Fallback-Prüfungen, 4 LUT-Raster plus Alphaprüfungen in nativem Software-GL, 12 Regressionstestskripte. Browser-WebGL-Gate blockiert.
   - V21.9: 40 Farbprüfungen, 12/12 Regressionstestskripte, 66/66 Syntax; unabhängige FFmpeg-Dekodierung. Hersteller-LUTs nicht erreichbar.
   - V21.8: 65/65 Syntax; 19 Farbprüfungen, 12 Regressionstestskripte, zusätzlicher Effekt-/Realbildtest. Alle drei neuen Farb-/Effektexporte 30/30. Keine Produktionsfreigabe.
   - V21.7: 65 Syntaxchecks, 15 neue Audiofälle, 14 zusätzliche Regressionsskripte nach Wiederholung, zehn Impulsexporte inkl. vier unter JS-Last; unabhängige FFmpeg-Dekodierung.
   - V21.6.1: 65 Syntaxprüfungen, 14 abschließende Skripte (11 Regressionen einschließlich Präzision, plus Touch, Sync, Mehrspur); Erstfehler im Testprotokoll und schwankender AV-Versatz dokumentiert.
   - V21.5: 65 Syntaxprüfungen, 10 Regressionen nach Testadapterkorrektur, 3.000-Clip-Roundtrip und Scrollstress, A/V-Dekodierung. Keine vollständige Qualitätssicherung aller möglichen Kombinationen.
   - V21.4: 10 abschließende Browser-Skripte, 65 Syntaxprüfungen, 36.000 Grenzpositionen und 4K-Vergleich; Vorlauf-Fehler und Korrektur im Prüfbericht dokumentiert.
   - V21.3: 19 gezielte Fälle mit IndexedDB-Testdouble und realer Medien-Dekodierung bestanden. 7 ausgewählte Regressionen vor letzten Schutzkorrekturen bestanden. 65 JavaScript-Blöcke syntaktisch gültig.
   - V21.2: 65 Syntaxprüfungen, 13 gezielte Cache-Tests mit IDB-Testdouble, 7 ausgewählte Browser-Regressionstestskripte nach Wiederholung bestanden; echter IDB-Neustarttest blockiert.
   - V21.1: 64 Syntaxprüfungen, 15 bisherige Browser-Testskripte, 13 neue Wiederherstellungs-/Medienfehlerfälle, finale UI- und Präsentationswiederholung. Test-Cloud simuliert.
   - Audit V20.58: Neu: 62 Syntaxblöcke, Regressionen, Live-Datenprüfung; vollständiger Lint-/CI-/Cloud-Gate fehlt.

27. [~] Eigenständige mobile Bedienoberfläche — teilweise: V20.50 Hauptnavigation und V20.53 kompakte Studio-Navigation, Werkzeuge, Spurwahl und eingebettete Live-Vorschau; echter Geräte- und Gesamttest offen.

   - V22.36: Mobile Schnellleiste, Öffnen-Dialog, Audio-Belegungsanzeige; reale Bedienung der neuen Version offen.
   - V22.22: Mobile Beat- und Fade-Bedienelemente mit Umbruch und Mindesthöhe; physischer Gerätetest offen.
   - V22.21: Mobile Ripple-Auswahl im vorhandenen Dialog, Standard inaktiv; physischer Touch-Test offen.
   - V22.20: Präzisionsdialog mit numerischen Eingaben und einspaltigem mobilen Layout; echter Gerätetest ausstehend.
   - V22.18: Medien-Sprung nutzt bestehende mobile Navigation zum Schnittbereich; Testdouble, kein echtes Touch-Gerät.
   - V22.17: Mobile Bedienelemente mit Mindestzielgröße 44 px im neuen CSS; Browserwirkung offen.
   - V22.16: Wartungszugriff im vorhandenen Mobilmenü; technische Aktionen in einspaltigem Raster bei <=380 px. Echtes Gerät offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Mobile Layoutregression und Smart Preview bestanden.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: 24 Layoutkombinationen, Docking und mobile Cache-Bedienung geprüft.
   - V22.4: Mobile 390-px-Ansicht und 24 Layoutfälle erneut geprüft; keine physische Geräteprüfung.
   - V22.3: Smart-Preview und Layout erneut geprüft, keine neue echte Smartphone-Messung.
   - V22.2: Mobile Breite geprüft, keine neue physische Geräteprüfung.
   - V22.1: Sparsam-Modus 360–540p, adaptive Vorschau 360–720p und manueller Modus; vier zusätzliche Viewports, keine horizontale Überbreite. Physische Geräte offen.
   - V22.0: Mobile Diagnose im Startbereich, kompakte aufklappbare Gruppen, manuelle Leistungsprofile; reale Bedienung offen.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Neues Kamera-Farbpanel mit manueller Quellenauswahl; 390-px-Layout und bisherige 24 Layoutkombinationen.
   - V21.8: 24 Layoutkombinationen und Grading auf mobilem Viewport geprüft.
   - V21.7: Mobile Layoutregression erfolgreich, echte Android-Bedienung offen.
   - V21.6.1: 24 Layoutkombinationen und emulierte Touch-Gesten, physisches Gerät ausstehend.
   - V21.5: Mobile Detailansicht mit ca. 72 CSS-Pixeln je gleich langem Clip im Test, Clipnummer und manuelle vollständige Ansicht; echter Touch-Gerätetest offen.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 24 Layout-Kombinationen und kompakte Studio-/Review-Oberfläche; reales Gerät offen.
28. [x] Kompakte Hauptnavigation — V20.50: vier mobile Arbeitsbereiche, Menü, 24 Layout-Kombinationen geprüft.
   - V22.16: Bestehendes Menü auch auf Desktop; keine zusätzliche Hauptnavigation. 251 statische HTML-IDs erhalten.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Präsentations- und UI-Navigation erneut geprüft.
   - V22.4: UI-Regression mit 24 Layoutkombinationen erfolgreich.
   - V22.3: 24 Layoutkombinationen erneut geprüft.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Kompakte Navigation in 24 Layoutkombinationen erneut geprüft.
   - V22.0: Mobile Hauptnavigation in 24 Layoutfällen erneut geprüft.
   - V21.9.1: Kompakte Navigation in 24 Layoutkombinationen erneut geprüft.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Mobile Navigation in 24 Layoutkombinationen erneut geprüft.
   - V21.6.1: Mobile Hauptnavigation und 24 Layoutkombinationen erneut geprüft.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Navigation über vier Ansichten und sechs Größen geprüft.
29. [~] Live-Vorschau für Smartphones optimieren — V20.53: eingebettet im Werkzeugbereich statt schwebend, Instagram-Ansicht und Bedienleiste ohne horizontalen Überlauf; Desktop wieder frei verschiebbar. Lokaler Chromium und emulierter Touchscreen bestanden; realer Android-Test ausstehend.
   - V22.17: Live-Vorschau: flexible Umbrüche der Steuerleisten und mobile Mindestzielgrößen; keine Änderung von Position oder Bildformat.
   - V22.8: 33 Smart-Preview-Prüfungen erneut bestanden.
   - V22.7: 33 Smart-Preview-Fälle; Original-only-Export unabhängig dekodiert.
   - V22.6: 33 Smart-Preview-Fälle, rot/blau Original-only-Nachweis.
   - V22.5: 33 Smart-Preview-Prüfungen inklusive Original-only-Export vor letzter isolierter Profil-UI-Erweiterung; aktive/gewählte Proxy-Profile getrennt angezeigt.
   - V22.4: Smart Preview 33 Fälle, Original-/Proxy-Trennung tatsächlich exportiert; keine neue Akku-/GPU-Messung.
   - V22.3: Angedockte Vorschau und Original/Proxy-Trennung erneut geprüft; keine neue Gerätedemonstration.
   - V22.2: Standardmäßig angedockte Desktop-Vorschau; optional frei schwebend, bei geöffneten Performance-Werkzeugen automatisch angedockt. Hit-Test erfolgreich.
   - V22.1: Adaptiver Qualitätswechsel 540→360p unter künstlicher Renderlast während echter Wiedergabe, 1080p-Ausgabeeinstellung und Schnittstand unverändert; manuelle Vorschauauflösung, Mobilprofil und Telemetrie implementiert. Physischer Android-Test offen. Automatische Proxy-Erstellung mit Unterbrechung und erneutem Start im Browser geprüft.
   - V22.0: Manuelle 720p-/1080p-Exportprofile; keine separate adaptive Vorschau-Auflösung oder tatsächlicher Smartphone-Benchmark.
   - V21.9.1: Vorschau/Export-Canvas im CPU-Fallback pixelgleich; Hardware-GPU, mobile Leistung und Display-Farbmanagement ausstehend.
   - V21.9: Vorschau-/Export-Canvas am getesteten Bild pixelgleich; CPU-Pfad bei 4K zu langsam für Echtzeit, Smartphone offen.
   - V21.8: Vorschau-/Export-Canvas bei neuem Grading und zusätzlichem Effekt-Look pixelgleich; echter WebM im Testframe mit 0,86 bzw. 1,49 RGB-MAE. Physische Geräte offen.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Layout-/Präzisionsprüfung; keine neue reale Geräteprüfung oder vollständige Fokusmatrix.
   - V21.5: Vorschaubilder: echte dekodierte Filmstreifen im mobilen Detailzoom, LRU-Limit 240 Bilder/4 MiB geschätzte Stringdaten, maximal 40 wartende Detailjobs. Kein unabhängiger Benchmark mit 20 langen 4K-Quellen.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: eingebettete Instagram-Vorschau und Desktop-floating im Studio-Test; physische Geräte offen.
30. [~] Mobile Timeline und Touch-Steuerung — teilweise: Spurwahl und Feinschnitt verkleinert; Umschalten und Ausklappen im Browser geprüft. Physische Touch-Gesten, längere Projekte und tatsächlicher Feinschnitt noch umfassend prüfen.

   - V22.41: Mobile Layoutregressionen bestanden, physisches Dragging und Schnittbefehle auf Android weiterhin offen.

   - V22.36: Touch-Drag kontinuierlicher RAF-Randscroll, begrenzte Vorschau/Commit, gleicher Spur Kollisionsschutz und Positionsfeld, Duplizieren, Einfügen, Spurwechsel, Trim; A3/A4 separat; frühere Überlappungen bleiben unverändert. Physischer Retest offen.
   - V22.24: Audio-QC im Mixer als separater Dialog, Beat-Referenzvergleich einklappbar; CSS auf schmale Viewports ausgelegt, tatsächliche Touch-/Layoutprüfung offen.
   - V22.23: Mobile Touch-Ziele für neue Aktionen auf 44 px festgelegt; physische Bedienung nicht geprüft.
   - V22.22: Beat-Magnet in vorhandener Snap-Logik, keine neue physische Touch-Abnahme.
   - V22.21: Ripple-Spurwahl mit 44-px-Labelhöhe; Sperren werden in der Auswahl deaktiviert; reale Bedienung offen.
   - V22.20: Kein neuer Drag-Modus; sichere neue Dialogaktionen und bestehende Trim-/Navigationsregressionen.
   - V22.19: Drei zusätzliche Schaltflächen mit 44 px CSS-Mindesthöhe; Busy-/Drag-Schutz geprüft, kein echtes Touch-Gerät.
   - V22.18: Direkte Clipnavigation und mobile Bedienelemente erweitert; Drag-/Busy-Sperren geprüft, reale Touch-Abnahme offen.
   - V22.17: Timeline-Button Zum Abspielkopf: begrenzter Scrolloffset, berücksichtigt Spurköpfe; fünf Geometrie-/Grenzprüfungen plus Quelltest.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: 22 Präzisionsfälle erneut bestanden.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: 22 Präzisionsprüfungen erneut bestanden; reale Touch-Prüfung offen.
   - V22.4: Präzisionssuite bestanden, keine neue physische Touch-Matrix.
   - V22.3: 22 Präzisionsprüfungen erneut bestanden; kein neuer physischer Touch-Test.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: 22 Präzisionsprüfungen einschließlich Bildschritte, Undo/Redo, Zusatzspuren und mobiler Layoutprüfung erneut bestanden; physische Touch-Gesten offen.
   - V22.0: 22 Präzisionsfälle erneut; kein neuer physischer Touch-Test.
   - V21.9.1: 22 Präzisionsprüfungen erneut bestanden; keine neue physische Touch-Serie.
   - V21.9: 22 Präzisionsprüfungen erneut bestanden; keine neue physische Touch-Prüfung.
   - V21.8: 22 Präzisionsfälle erneut; keine neue physische Touch-Gestenprüfung.
   - V21.7: 22 Präzisionsprüfungen und 11 Touch-/Branding-Gruppen erneut bestanden; reale Touch-Gesten offen.
   - V21.6.1: Emulierte Touch-Trimmung mit Magnet, Undo/Redo, Gestenabbruch, Hauptclip-/Overlay-Verschiebung und Sperspur bestanden; physisches Smartphone offen.
   - V21.5: Bei 3.000 gleich langen Clipreferenzen gezielter Clipnummer-Sprung, 136 Scrollwechsel in 30 s, max. 12 Hauptclip-Elemente im mobilen Detailfenster. Physische Touch-Gesten, komplexe Mehrspur- und lange Projektsitzungen offen.
   - V21.4: Timeline-Rendern mit gebündeltem DOM-Ersatz und Medienlookup optimiert; keine neue physische Touch- oder Großprojektprüfung.
   - Audit V20.58: Neu: Spurumschaltung, Feinschnitt-Menü; keine neue physische Touch-/Trimmmatrix.
31. [~] Werkzeugmenüs und ausklappbare Bedienfelder — teilweise: V20.53 vereinheitlichte Werkzeugleiste, Assistenz/Studio/Suche/Effekte und Feedback; weitere Inspector-Reduktion offen.

   - V22.41: Kontextmenü/Toolbar/Inspector verwenden einheitliche Befehlszuordnung; echte Erreichbarkeit offen.

   - V22.36: Schnellzugriff fest oberhalb Navigation; Auswahl-/Mixer-Panels auf Abruf, Review-Liste standardmäßig sichtbar. Retest offen.
   - V22.25: Eingeklappter Kandidatenbereich im Beat-Werkzeug; Buttons werden nur bei Modellwechsel neu erzeugt; Geräte-/Touch-Abnahme offen.
   - V22.24: Neue Optionen in bestehendem Audio-Inspector, Referenzprüfung in Beat Sync, Audio-QC nur auf Abruf. Keine zusätzliche dauerhafte technische Statusanzeige.
   - V22.23: Rhythmusnavigation und Hörprobe innerhalb Beat-Sync; Crossfade im Zusatzspur-Inspektor, kein neues Startfenster.
   - V22.22: Neue Optionen in bestehendem Beat-Sync und Mehrspur-Inspector statt neuer Daueranzeige.
   - V22.21: Neue einklappbare optionale Spur-Verknüpfung im vorhandenen Präzisionsdialog; getrennte Wartung unverändert.
   - V22.20: Neue Modi im vorhandenen Präzisionsdialog statt zusätzlicher Fenster; Wartungsbereich unverändert.
   - V22.19: Neue Präzisionsaktionen in bestehender Clipnavigation, kein zusätzliches Dialogfenster.
   - V22.18: Neue Filter und Clipnavigation kompakt in vorhandenen Medien-/Timeline-Bereichen; Wartungsbereich unverändert.
   - V22.17: Mobile Schnellaktionsbeschriftung folgt geöffnetem/geschlossenem Zustand, keine zusätzliche Navigationsfunktion.
   - V22.16: Wartungsbereich und Schnellaktionen geschlossen; explizite Öffnung und Schließen inklusive Fokusführung geprüft.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Cache-Verwaltung um Sitzungs-Zwischenstand und Verwerfen-Button ergänzt.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Neue Profil- und Medienanalyse-Aktionen im Performance-Panel; mobile Layoutprüfung.
   - V22.4: Neue Proxy-Bildraten-Auswahl; Cache-/Bedienregression inklusive Docking.
   - V22.3: Cache-/Bedienprüfung: Startbutton bei angedockter Vorschau erreichbar, Moduswahl neu.
   - V22.2: Proxy-Werkzeuge bei offener Vorschau erreichbar; Metadatenzeile ergänzt.
   - V22.1: Performance-Menü um drei Modi, manuelle Vorschauauflösung und Leistungsanzeige ergänzt; alte manuelle Einstellung bleibt erhalten.
   - V22.0: Neue Diagnoseergebnisse einklappbar; übrige Werkzeugmenüs nicht gezielt neu gestaltet.
   - V21.9.1: Neue Backend-Anzeige und CPU-Schalter im Kamera-Farbpanel; mobile Darstellung geprüft.
   - V21.9: Kamera-Farbmanagement innerhalb Fire Color Grading; separater Metadatencheck und Originalvergleich.
   - V21.8: Neue zwei Gradingregler, zwei Profile und Histogrammvergleich; kompakte mobile Anordnung geprüft.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Präzisionsbedienung und Zusatzspur-Steuerung geprüft; keine neue vollständige Werkzeugüberarbeitung.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Studio-Toolmenü, Color Grading, Suche und Feedback erreichbar; weitere Reduktion offen.
32. [~] Redundante Navigationselemente entfernen — teilweise: kompakte Profile und Studio-Leiste; getrennte Exportaktionen behalten, weitere Redundanzen prüfen.

   - V22.36: Projektordner-Zuordnung nur einmal unter Fassung verwalten; direkte Öffnen-Aktion; Konflikt-Link ins bestehende Team-Projekte-Menü.
   - V22.19: Vorhandene Präzisionsknöpfe behalten; widersprüchliches Verhalten am Projektende korrigiert, keine neue Hauptnavigation.
   - V22.18: Vorhandenen Clipnummern-Sprung auch für kleine Projekte sichtbar gemacht, Schalter Alle Clips weiterhin nur für große Projekte bzw. aktive Vollansicht.
   - V22.17: Eindeutige mobile Beschriftung statt nichtssagendem Ellipsensymbol; keine neuen redundanten Exportaktionen.
   - V22.16: Zwei redundante Export-Profilaktionen entfernt; primärer Exportbutton und Profilwahl erhalten. Desktop-Sicherungsbutton durch vorhandenen Menüeintrag ersetzt.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Vorhandenen Performance-&-Proxy-Bereich erweitert statt paralleles Menü anzulegen; weitere UI-Reduktion offen.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Oberfläche gesichtet, 24 Layouttests; keine umfassende Redundanzbereinigung in diesem Release.
33. [~] Mobile Vollbild- und Fokusansicht
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Präsentationstests mit sechs Größen; reale Geräteprüfung offen.
   - V22.4: Smart-Preview-Regression, kein neuer gezielter Geräte-Vollbildtest.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Vorschauauflösung bleibt von Export getrennt; mobile Vollbild-/Fokusfunktion nicht separat neu getestet. Bei angehefteter Desktop-Vorschau konnte der Proxy-Button überdeckt werden; Schließen der Vorschau ermöglichte den Test. Bedienungsverbesserung offen.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Vorbeleg: Vollbild-/Fokuscode vorhanden; nicht gezielt erneut getestet.
34. [~] Hoch- und Querformat optimieren — teilweise: 24 Layout-Kombinationen ohne horizontales Überlaufen; funktionale Touch-/Vorschautests offen.

   - V22.36: CSS-Raster und Umbruch für schmale Viewports; reales Hoch-/Querformat ausstehend.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: 24 Layoutkombinationen geprüft.
   - V22.4: 24 Layoutkombinationen erneut geprüft, reale Rotation offen.
   - V22.3: Vier Smart-Preview- und 24 UI-Layoutkombinationen bestanden.
   - V22.2: Desktop- und mobile Breite im Browsertest geprüft.
   - V22.1: 24 bisherige und vier zusätzliche Layoutprüfungen, 16:9-Export bei 1280×720 und unabhängiger Vorschau. Physische Geräte offen.
   - V22.0: Diagnosedialog in 6 Größen inklusive Querformat; übrige 24 Layoutkombinationen geprüft. Kein echter Gerätetest.
   - V21.9.1: 24 Layoutkombinationen bestanden; keine neuen physischen Geräteprüfungen.
   - V21.9: 24 Layoutkombinationen erneut geprüft; keine physische Geräteprüfung.
   - V21.8: 24 Layoutkombinationen; tatsächlicher SDR-Farbexport im Quer- und Hochformat geprüft.
   - V21.7: 24 Layoutkombinationen erneut bestanden.
   - V21.6.1: 24 Layoutkombinationen und emulierte Touchprüfung in 844×650; echtes Hoch-/Querformatgerät offen.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Hoch-/Querformat-Viewportprüfung inkl. 844x390; funktionaler Gerätewechsel offen.
35. [x] Sichtbarer Speicherbutton im Schnittstudio — V20.50: öffnet vorhandenen Team-Projekte-Dialog; lokaler Speicherweg über Menü getestet, echter Cloud-Speichervorgang separat offen.

   - V22.36: Sichtbarer Schnitt-Speichern-Button praktisch verwendet; Schnitt öffnen daneben ergänzt.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Speicherbutton im UI-/Publishing-Test erneut geprüft.
   - V22.4: UI-Speichern und Backup erfolgreich.
   - V22.3: Speicherbutton im UI-Regressionsskript erneut geprüft.
   - V22.2: Speicherbutton im UI-Regressionsskript erneut geprüft.
   - V22.1: Speicherbutton und lokales Speichern erneut im UI-Test geprüft.
   - V22.0: Speicherbutton und Team-Projektdialog erneut geprüft.
   - V21.9.1: Speicherbutton erneut über UI-Regression geprüft.
   - V21.9: Speicherbutton im UI-Regressionsskript erneut geprüft; reale Cloud offen.
   - V21.8: Speicherbutton im UI-Regressionsskript erneut erfolgreich.
   - V21.7: Speicherbutton im UI-Test erneut bestanden.
   - V21.6.1: Sichtbare Speichern-Aktion in UI-Regression geprüft.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Speicherbutton, manueller Save und erneuter Versuch nach Snapshot-Fehler bestanden.
36. [x] Projekt Review direkt aus dem Schnittstudio veröffentlichen — V20.56: nach erfolgreichem Export öffnet der Studio- oder Ergebnisbutton den Dialog „Speichern & veröffentlichen“. Explizite Bestätigung; Team-Projekt ggf. anlegen, Snapshot speichern und rücklesen, Datei hochladen, Review öffnen. Kein manueller Versionspicker für interne Exporte. Ohne Export direkter Zugang zu Exportoptionen. Echter Cloud-API-/Android-Test offen.

   - V22.36: Abschluss im bisherigen Funktionsumfang: Nutzer bestätigt tatsächlichen Export und Teilen ins Projekt Review; Screenshot 15:43 zeigt veröffentlichte Fassungen Schnitt 001 und 003, Revision 3, 6,34 MB; neuer Hotfix noch nicht physisch getestet.
   - V22.26: Fassungsveröffentlichung übernimmt aus verifizierter Revision den Namensvorschlag und eindeutigen Medienordner; Testdouble für tatsächlichen Upload-Code, keine Live-Cloud.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Publishing-Regression lokal bestanden.
   - V22.5: Publishing-Test nach Korrektur des alten Hook-Namens bestanden; Storage simuliert.
   - V22.4: Publishing-Regression mit echtem lokalen Export und simuliertem Upload bestanden.
   - V22.3: Publishing-Regression bestanden, Cloud simuliert.
   - V22.2: Publishing-Regression bestanden vor letzter Proxy-Cadence-Korrektur.
   - V22.1: Publishing-Regression: echter lokaler Export und simulierter Storage-Upload mit exakter Revision. Echte Cloud-API offen.
   - V22.0: Publishing-Regression inkl. tatsächlichem lokalem Export und simulierter Veröffentlichung.
   - V21.9.1: Publishing-Regression mit simuliertem Storage erfolgreich.
   - V21.9: Publishing-Regression mit simuliertem Storage erfolgreich; keine reale LUT-Veröffentlichung.
   - V21.8: Smart Publishing im simulierten Cloud-Ablauf erneut bestanden.
   - V21.7: Interne Export-/Versionszuordnung und Publizieren mit simuliertem Storage erneut bestanden.
   - V21.6.1: Smart-Publishing-Regression erneut bestanden, Storage simuliert.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Publishing-Regression mit exaktem Stand und simuliertem Upload erneut erfolgreich.
   - Audit V20.58: Neu: zwei Publikationsabläufe mit simuliertem Storage und real gerendertem Export; echte API offen.
37. [~] Automatische Verknüpfung von Schnittstand und Export — Konkretisierung von 15. V20.56: exportiertes Blob an Snapshot, Medienreferenzen und Projektkontext gebunden; veränderte Daten seit Export werden abgewiesen, identische Revision wiederverwendet, bestätigter Schnittstand vor Upload verifiziert. Fremde importierte Videodateien bleiben manuell zuzuordnen. Kein kryptografischer serverseitiger Nachweis; Wiederholschutz nur im aktuellen Ergebnis/Sitzung. Simulierte Browser- und Live-SQL-Tests bestanden; reale API ausstehend.

   - V22.36: Revisionsverknüpfung und Rückkehr ins Studio am Gerät bestätigt; vollständige Export-/Mehrgeräteprüfung offen.
   - V22.31: Ergebnis- und Downloadbereinigung unabhängig von revoke/load; Fehler des Nachweis-Hooks wird weiterhin weitergegeben. Staged Export bleibt bei Hook-Fehler nicht freigegeben. Keine reale Veröffentlichung.
   - V22.29: Ergebnisbereinigung entfernt Download-Link vor Medien-Reset; gescheiterter load()-Aufruf lässt keinen alten Download sichtbar. Serverseitiger Nachweis bleibt offen. 
   - V22.28: Vor Abschluss sichtbares Resultat erst nach abschließender Abbruchprüfung; staged URL und Exportnachweis bei Fehler verworfen.
   - V22.26: Schnittrevision wird in unverändertem ID/Revision-Link gespeichert; bei stale Ergebnis Upload verhindert bzw. staged Datei zur Bereinigung übergeben. Live-Storage offen.
   - V22.8: 30/30 Bilder aus dem Original statt roter Proxy-Datei exportiert.
   - V22.7: Erneuter Original-only-Export belegt; keine neue Live-Publishing-Prüfung.
   - V22.6: Original-only-Export und Publishing-Regression erneut bestanden.
   - V22.5: Original-only-Export und exakte Publikationszuordnung erneut geprüft; kein Live-Upload.
   - V22.4: Original-only-Export 30/30, Publishing-Snapshot-Abgleich und stale export Schutz bestanden.
   - V22.3: Original-only-Test erneut: rote Vorschau, blaues Original im 1280×720-Export, 30/30 Bilder.
   - V22.2: Original-only-Export unabhängig dekodiert: rote Proxy-Vorschau, blaues Original, 1280×720, 30/30 Bilder.
   - V22.1: Preview-Modi verändern Snapshot nicht; Original-only-Export und Publishing-Regression bestanden. Serverseitiger Inhaltsnachweis offen.
   - V22.0: Versionszuordnung, Konflikt und veralteter Export im Publishing-Regressionstest erneut geprüft.
   - V21.9.1: Export-Snapshot-Zuordnung im Publishing-Test mit simuliertem Cloud-Client erneut geprüft; Backend-Wahl nicht Teil der Projektdaten.
   - V21.9: Snapshot enthält zugeordnetes LUT-Raster; alte Projekte ohne LUT unverändert. Verknüpfung simuliert geprüft, Cloud-Limit 512 KiB beachten.
   - V21.8: Snapshot-Roundtrip für neue Gradingwerte und Publishing-Regression; kein echter Cloud-Upload.
   - V21.7: Smart-Publishing-Regression mit tatsächlichem lokalem Export und simulierter Veröffentlichung bestanden.
   - V21.6.1: Export mit bestätigter Revision, veralteter Export, doppelte Veröffentlichung, Konflikte erneut geprüft (simulierte Cloud).
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Publishing/Revisionstest erneut erfolgreich; kein neuer Live-Cloud-Test.
   - Audit V20.58: Neu: veralteter Export, falscher Readback, doppelter Upload und Fehler im Versionsnachweis werden blockiert. Sitzungübergreifende Idempotenz offen.
38. [~] Gleichmäßige Bildabstände beim Android-MP4-Export
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Nur WebM-Proxy-Bildraster geprüft, kein nativer Android-MP4-Test.
   - V22.3: Native MP4 weiterhin nicht testbar; 90 konstante VP8-Zeitstempel pro 4K-Proxy geprüft.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Native Diagnose prüft 12 erwartete Encoder-Zeitstempel sowie zwei Farbstichproben; 7 simulierte Fälle. Realer Android-MP4-Export und vollständige Frame-Abstände nicht neu geprüft.
   - V22.0: Native MP4-Konfigurationsprüfung vorbereitet; tatsächliche Android-MP4-Bildabstände weiterhin offen.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Kein neuer Android-MP4-Test.
   - V21.7: Kein neuer realer Android-MP4-Test; Impulstest betrifft VP8/Opus, keine Aussage über native MP4-Bildabstände.
   - V21.6.1: VP8-Impulstest 70 ms/10 ms Tonversatz; tatsächliche Android-MP4-Bildabstände weiterhin offen.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: VP8/WebM-Zeitstempel und A/V-Impulstest geprüft; Android-MP4 weiterhin nicht erneut getestet.
   - Audit V20.58: Offen: keine neue reale Android-MP4-Bildabstandsmessung.
39. [x] JSON-Optionen aus der normalen Benutzeroberfläche entfernen — in V20.50 die primären Projekt- und Feedback-Dateiaktionen sowie Export-Prüfbericht und JSON pro lokalem Projekt in Sicherungsbereich verschoben; technische Hinweise und Sicherungsdialoge dürfen weiterhin Dateiformate nennen.
   - V22.16: Abnahmebericht-JSON-Aktionen ausschließlich im bewusst geöffneten Wartungsbereich; bestehende Berichtsimportversionen erhalten.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: UI-Sicherung/Sharing Regression bestanden.
   - V22.4: UI-Speicher-/Backup-Regression bestanden; keine neue gezielte JSON-Oberflächenprüfung.
   - V22.3: UI-Sicherung und Backup im Regressionstest erneut geprüft.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: JSON-Sicherungsaktionen weiterhin außerhalb der normalen Arbeitsansicht; UI-Regression bestanden.
   - V22.0: JSON-Sicherung weiterhin im Sicherungsbereich, neuer optionaler Diagnosebericht als Datei; UI-Regression bestanden.
   - V21.9.1: Reguläre UI ohne exponierte JSON-Option im Layouttest geprüft.
   - V21.9: Regressionsprüfung: JSON-Export weiterhin aus normaler Ansicht ausgelagert.
   - V21.8: JSON-Sicherungen im UI-Test weiterhin im separaten Bereich.
   - V21.7: JSON-Sicherungsbereich im UI-Test erneut geprüft.
   - V21.6.1: JSON bleibt aus primärer Oberfläche ausgeblendet; UI-Regression bestanden.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: primäre JSON-Optionen versteckt, Sicherungsweg erreichbar; nicht jede technische Beschriftung entfernt.
40. [x] Zentralen Bereich für Datensicherung und Wiederherstellung einrichten — Dialog und lokaler Projekt-JSON-Download im Browser getestet; Import und echte dauerhafte Speicherung separat prüfen.

   - V22.36: Direktes Öffnen führt in vorhandene Sicherungswege; keine automatische Cloud-Öffnung ohne Wahl.
   - V22.16: System & Wartung getrennt vom kreativen Bereich; bestehender Sicherungsdialog über Menü erreichbar, Recovery-Banner unverändert.
   - V22.12: Ergänzung um lokal exportierbare und überprüfbare Diagnoseberichte; keine Änderung des echten Projekt-JSON.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Lokale Sicherung, Wiederherstellung und UI-Regression bestanden.
   - V22.4: Sicherungs- und Wiederherstellungsregressionen bestanden.
   - V22.3: UI-Backup und Projektwiederherstellung erneut geprüft.
   - V22.2: Lokaler Backup-/Speicherweg im UI- und Wiederherstellungstest erneut geprüft.
   - V22.1: Lokaler Backup-Dialog und Projektwiederherstellung erneut geprüft.
   - V22.0: Sicherungsdialog, lokales Projekt und heruntergeladene Projektdatei erneut geprüft.
   - V21.9.1: Lokale Sicherungsdialoge und Wiederherstellung erneut getestet; kein echter IndexedDB-Neustarttest.
   - V21.9: Lokaler Backup-Download erneut geprüft; LUT-Snapshot-Roundtrip separat geprüft.
   - V21.8: Lokale Projektsicherung und Backup-Download erneut erfolgreich.
   - V21.7: Lokale Sicherung und Wiederherstellung erneut geprüft.
   - V21.6.1: Sicherungsdialog und lokale Sicherungsdatei erneut geprüft.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Sicherungsdialog und heruntergeladene lokale Projektdatei validiert. Vollständiger Wiederherstellungstest separat.
41. [~] Automatische Cloud-Sicherung der Schnittstände optimieren — V20.56: standardmäßig bei verbundenem Team-Projekt, im sichtbaren Studio bei Bearbeitungspause (15 s stabil, frühestens 60 s seit letzter Speicheraktion); unveränderte Revision nicht erneut schreiben; Ausschalter, Speicherstatus, Konflikt- und Fehlerstopp; keine automatischen neuen Projekte und keine Speicherung von lokalen Originalvideos. Zeitgesteuerte Tests mit simulierter Uhr und Cloud bestanden; echter angemeldeter Cloud-Test und Verhalten über Sitzungen hinweg offen.

   - V22.36: Screenshot 15:30 zeigt V3 in Cloud gesichert nach Änderung ohne manuellen Save; Neustart-Persistenz und Mehrsitzungsnachweis offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Autosave-Regression lokal bestanden.
   - V22.5: Sechs Autosave-Fälle bestanden; simulierte Cloud.
   - V22.4: Autosave-Regressionen bestanden (inkl. unklarer Bestätigung).
   - V22.3: Autosave-Regressionsskript bestanden, Cloud simuliert.
   - V22.2: Autosave-Regression bestanden vor letzter Proxy-Cadence-Korrektur.
   - V22.1: 6 Autosave-Fälle nach Wiederholung bestanden; anfänglicher Import-Timeout unter Paralleltests dokumentiert, echte Cloud-Autosave-API weiterhin offen.
   - V22.0: 6 Autosave-Prüfungen mit simulierter Uhr und Cloud erneut bestanden.
   - V21.9.1: 6 Autosave-Prüfungen mit simuliertem Cloud-Client erneut bestanden.
   - V21.9: Sechs Autosave-Fälle simuliert bestanden; eingebettete LUTs können Cloud-Revisionslimit überschreiten, Warnung ergänzt.
   - V21.8: 6 Autosave-Fälle nach separater Wiederholung bestanden; Cloud simuliert.
   - V21.7: Sechs Autosave-Fälle bestanden; echter Cloud-Write offen.
   - V21.6.1: 6 Autosave-Prüfungen erneut bestanden (simulierter Client/Uhr).
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Autosave-Regression erneut erfolgreich, echte Cloud-API weiterhin offen.
   - V21.1: Lokale Sicherung erst nach bestätigtem Rücklesen als erfolgreich anzeigen; Cloud-Autosave unverändert, bisherige Regressionen bestanden.
   - Audit V20.58: Neu: 6 Autosave-Testgruppen, Snapshot-Fehler entsperrt Speichern; echte Cloud und Verhalten über Sitzungen offen.


## Rückmeldungen aus dem gemeinsamen Rundgang (08.12.2026)

42. [~] Echte Projektordner in der Team Cloud (z. B. Ostern, Weihnachten, Lumagica), anklickbar mit allen zugeordneten Clips — teilweise: V20.52 gemeinsame Projektzuordnung über pf_videos.project_folder, Cloud-Migration live, UI mit Testdaten geprüft. Lokale Altzuordnungen nur als Vorschlag, ausdrücklich bestätigen. Echte Browser-API-/Mehrbenutzertests offen; keine eigenständigen leeren Ordner, keine automatische Umbenennung aller Clips.

   - V22.36: Screenshot 15:43 zeigt beide Fassungen im Ordner test; Nutzer bestätigt Zuordnung/Filter, keine Mehrbenutzerabnahme.
   - V22.26: Projekt-Review übernimmt eindeutige Ordner aus der Bibliothek; bestehende Fassungen können per bestehendem konfliktgeschütztem Ordner-Update zugeordnet werden. Filter nutzt Ordner/Link/unzugeordnet; echte RLS- und Teamprüfung offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: gemeinsame Ordnerzuordnung mit simuliertem Server und lokale Altzuordnung geprüft; reale Cloud-API/Team offen.
43. [~] Vorschaubilder für jeden Clip in der Medienbibliothek — teilweise: V20.51 automatische sichtbarkeitsabhängige Frame-Vorschau, höchstens zwei gleichzeitige Abrufe, Sitzungscache; lokaler Videotest bestanden; echte signierte Cloud-URLs, CORS und Mobilfunkverbrauch noch prüfen.

   - V22.36: Schwarze Review-Vorschaubilder beobachtet. Schwarzbildfilter und begrenzte Nachaufnahme während normaler Wiedergabe; bei CORS Platzhalter statt erzwungener Seek. Retest offen.
   - V22.18: Lokale Medienkarten zeigen Hauptspur-Verwendungen und Sprungaktion, Vorschaubilder und Relink-Button erhalten. Keine neue Thumbnail-Engine.
   - V22.17: Lokaler Dateinamensfilter mit Trefferanzahl, vollständigen Namen als Tooltip und mehrwortiger Unicode-Suche; keine neue Thumbnail-Engine.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Kein neuer Thumbnail-Test; bisheriger Nachweis übernommen.
   - V22.2: Proxy-Metadaten und Original-/Proxy-Zuordnung verbessert; keine neue Live-Thumbnail-Prüfung.
   - V22.1: Proxy-Vorschau ist tatsächlich dekodiert, aber keine neue reale Cloud-Thumbnail-Prüfung.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Wiederherstellung mit tatsächlicher Videodekodierung und Thumbnail geprüft; echte Cloud-URLs weiterhin offen.
   - V21.5: Timeline-Filmstreifen aktualisieren sichtbare Bildknoten direkt; viewportabhängige Warteschlange und begrenzter LRU-Cache. Echter Cloud-Thumbnail-Test weiterhin offen.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.1: Nachgeladene Originale erhalten ein aus dem Video dekodiertes Vorschaubild; echte Cloud-Downloads noch offen.
   - Audit V20.58: Neu: tatsächlich dekodierte lokale Vorschaubilder in Medien- und Review-Liste; Cloud-URL/CORS/Mobilfunk offen.
44. [~] Nur ein ausgewählter Clip gelb umrandet; andere neutral, auch bei Hover — V20.51 Einzelmarkierung im simulierten Cloud-Browsertest geprüft; echte Android-Bedienung noch prüfen.

   - V22.41: Ein aktiver Zielschlüssel plus markSelection; versteckte/gesperrte Ziele geschützt. Keine reale Mehrfachauswahl/Link-Unlink-Freigabe.
   - V22.40: Wiedereröffnet: Screenshots und PC-Praxistest V22.39 zeigen zusätzliche Hauptclip-Markierung bzw. falsche Werkzeugzuordnung. Eindeutige visuelle/operative Auswahl auf allen Spuren prüfen. PT-08, 12.
   - V22.18: Filter ersetzt Karten nicht; Auswahl und bestehende Markierung bleiben erhalten.
   - V22.17: Neutrale nicht ausgewählte Karten und goldener Auswahl-/Tastaturfokus im CSS, echte visuelle Prüfung offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: genau eine aktive Clipkarte im Test, Wechsel geprüft.
45. [~] Cloud-Einstellungen in den Login bzw. einen separaten Verbindungsdialog verschieben — teilweise: V20.51 Konfiguration im Login und expliziter Verbindungsbutton im Konto; echter Login-/Reconnect-Test offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Verbindungsdialog im Login gefunden; echter Login/Reconnect weiterhin offen.
46. [~] Dezentes Namenskürzel unten rechts am Clip (gewünschte Beispiele B/A/L) — teilweise: V20.51 tatsächlicher erster Buchstabe des hinterlegten Mitgliedsnamens; D/A/L im Test, keine erfundene Zuordnung; individuelle Kürzel konfigurierbar machen bzw. B klären.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: D/A/L aus Mitgliedsnamen im Test; individuelle B/A/L-Kürzel nicht festgelegt.
47. [~] Keine wiederholten Hinweise „Cloud-Einstellungen bereits eingerichtet“ im Team Review — teilweise: V20.51 gemeinsame Konfiguration in Login/Kontodialog verlegt; realer angemeldeter Test offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Vorbeleg: gemeinsamer Verbindungsdialog; angemeldeter realer Review-Check offen.
48. [~] Projektübersicht im Team Review mit gleichen anklickbaren Projektordnern und Clipansicht wie Team Cloud — teilweise: V20.52 gemeinsame Gruppen, Clipanzahl und direkte Auswahl im bestehenden Player, im Browser mit simulierten Cloud-Daten getestet. Echte Wiedergabe mit angemeldeten Teamkonten noch offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: gleiche Projektgruppen, Auswahl via Dropdown, Clipwechsel; echte Cloud-Wiedergabe offen.
49. [x] Arbeitsbereich-Reiter im Schnittstudio kompakter gestalten — V20.53 bei 390 px von 101 auf 46 px, Schnellaktionen weiterhin erreichbar.
   - V22.17: Kompakte Schnellaktionsbeschriftung und Zustandsanzeige im Mobilbereich.
   - V22.16: Schnellaktionen auch auf Desktop standardmäßig eingeklappt; normale Profilbeschreibung ausgeblendet, Fehlermeldungen bleiben sichtbar.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: UI- und Präzisionsregression bestanden; keine neue Größenmessung.
   - V22.3: Layout-Regressionsskript bestanden; keine neue Einzelmessung.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Kompakte Studiobereiche in UI-Regression geprüft; Performance-Panel in vier zusätzlichen Viewports.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Studio-Layout im allgemeinen 24-Fälle-Test erneut geprüft; keine neue Messung der Reiterhöhe.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Layout-Regression bestanden; keine neue Höhenmessung.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: kompakte Arbeitsbereich-Höhe 46 px bei 390 px.
50. [x] Intelligente Werkzeuge, Markierungen, Kommentare, Schnellzugriff und Filmeffekte einheitlich und platzsparend umgestalten — V20.53 zweireihiges Raster, bestehende Funktionen erhalten; Color Grading, Suche und Feedback im Browser getestet.
   - V22.22: Beat-Sync um Zielzeitsprung und Abweichung vom Export-Bildraster erweitert; keine neue visuelle Prüfung.
   - V22.21: Neue Auswirkungsvorschau für zeitgebundene Elemente; keine neue globale Bearbeitungsaktion oder Tastenkürzel.
   - V22.20: Quellmarkierungen beim Teilen deterministisch zugeteilt; absolute Marker und Zeitpositionen der Zusatzspuren bleiben unverändert.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: UI-/Präzisionsregression bestanden; keine neue gezielte Redesign-Messung.
   - V22.3: Layout-Regressionsskript bestanden; keine neue Einzelmessung.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Neue Performance-Steuerung nutzt vorhandenes Werkzeugmenü, kein neuer Hauptbereich; Layout-Regression bestanden.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Kamera-Farbpanel um Backend-Status und CPU-Umschalter ergänzt; mobile Darstellung ohne Überlauf.
   - V21.9: Neuer Bereich für Kamera-/Aufnahmeprofil und LUT je Original, alte Farblooks pixelgleich geprüft.
   - V21.8: Neue Farbregler und optionale weiche Lichtblenden im bestehenden Werkzeugbereich, kein zusätzlicher Hauptreiter.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Layout-/Präzisionsregression bestanden; keine neue vollständige Prüfung aller Effekte.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Grading-Menü, Schnellzugriff, Feedback erreichbar; keine vollständige Effekte-Matrix.
51. [x] Leiste Medien/Vorschau/Schnitt/Werkzeug oben fixieren — V20.53 bei Scrollpositionen im Schnitt- und Werkzeugbereich tatsächlich 0 px vom oberen Rand, in emuliertem Touchscreen ebenfalls.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: 24 Layoutkombinationen und Präzisionsprüfung, keine neue gezielte Sticky-Messung.
   - V22.3: Layout-Regressionsskript bestanden; keine neue Einzelmessung.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: 24 Layoutkombinationen ohne horizontales Überlaufen erneut geprüft; Sticky-Position nicht separat gemessen.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: 24 Layoutkombinationen bestanden; Sticky-Verhalten nicht separat neu vermessen.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Studio-Navigation bei Scroll 700/1100 px an Oberkante 0 px in beiden Reitern.
52. [x] Auswahl der Timeline-Spuren kompakter gestalten — V20.53 99 → 75 px bei 390 px, Spurumschaltung hin/zurück geprüft; Sichtbarkeit verändert nicht den Export.
   - V22.19: Bestehende Spurwahl erhalten; Fokus auf Overlay-/Audio-Elemente von den neuen I/O-Hauptspurkürzeln ausgeschlossen (Quellintegration).
   - V22.18: Vor-/Zurück-Navigation für Hauptspur-Clips getrennt von Einzelbildnavigation; keine Änderung der Spurwahl.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Präzisions-/Mehrspurregression bestanden.
   - V22.3: Präzisions- und Layoutregression bestanden; keine neue Einzelmessung.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: 22 Präzisionsprüfungen und 24 Layoutkombinationen erneut bestanden.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Zusatzspur-/Touchprüfung und gesperrte Spur geprüft; keine neue Höhenmessung.
   - V21.5: Bestehende Spurwahl erhalten; UI- und Audio-Regression bestanden. Sichtbarkeits-/Exporttrennung nicht erneut in sämtlichen Kombinationen geprüft.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Spurwahl 75 px, Umschalten geprüft; kein vollständiger Exporttest aller Spurvarianten.
53. [x] Feinschnitt-Bedienfeld verkleinern — V20.53 42 → 34 px geschlossen, kompakte dreispaltige Anordnung geöffnet. Sichtbarkeit und Zugriff geprüft; vollständige reale Touch-Trimmmatrix bleibt offen.
   - V22.22: Präzise Fade-Eingabe mit 1-ms-Schritten; bestehende Kompaktstruktur erhalten.
   - V22.21: Präzisionsdialog um optionalen Ripple ergänzt, vorherige Modi bleiben bestehen.
   - V22.20: Start/Ende numerisch; Tempo mit globaler Geschwindigkeit verrechnet, Vorab-Daueranzeige, Quellen- und Mindestlängenprüfung. Mobil-CSS statisch geprüft.
   - V22.19: Clipanfang und letztes Bild des Export-Rasters als Navigationsziele; Export-Raster ist nicht gleich tatsächliches Quellbild; Raster bei fünf Bildraten geprüft.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Präzisionssuite bestanden.
   - V22.3: 22 Präzisionsprüfungen erneut bestanden.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: 22 Präzisionsprüfungen einschließlich Feinschnitt, Bildschritte und gesperrter Zusatzspur erneut bestanden.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: 22 Präzisionsprüfungen erneut bestanden.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Feinschnitt: einzelne Exportbildschritte, magnetischer Touch-Trim, Undo/Redo, Abbruch und mobile Breite geprüft.
   - V21.5: Detailzoom verbessert Clipbreite; vollständige Feinschnitt- und Touch-Gestenmatrix nicht erneut geprüft.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Feinschnitt 34 px geschlossen und Bedienfeld erreichbar; physische Touch-Prüfung offen.
54. [x] Veröffentlichte Schnittfassung direkt im Projekt Review ansehen — teilweise: V20.54 sichtbare kompakte Fassungsauswahl, Versionsmetadaten, Lade-/Fehlerzustand und Player. Echtes lokales Video abgespielt, Cloud-Schnittfassungen mit simuliertem Client getestet; angemeldeter Storage-API-/Gerätetest offen.

   - V22.36: Abschluss im bisherigen Funktionsumfang: Nutzer bestätigt Wiedergabe und Versionswechsel beider Cloud-Fassungen; Screenshot 15:45 zeigt Player und verknüpfte Revision. Neue Listen-/Thumbnail-Bedienung unter 31/43, noch physisch nachzuprüfen.
   - V22.26: Projektfilter kombiniert Namen und tatsächliche Ordner-/Projektzuordnung, neue Fassung/Rückkehr setzen Filter zurück. UI- und Wiedergabeprüfung im Browser offen.
   - V22.17: Fassungsvergleich behält bei wiederholter Aktualisierung dasselbe DOM-Element; drei gezielte Testdouble-Prüfungen.
   - V22.16: Fassungsvergleich aus dem ausgeblendeten Produktionsstatus gelöst. Sichtbarkeit, Aufruf und Auswahlgrenzen mit DOM-Testdouble geprüft.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Connected Workflow erneut geprüft mit simulierten Review-Daten.
   - V22.4: Connected Workflow/Projekt Review mit simulierten Cloud-Daten getestet; echte Storage-Wiedergabe offen.
- V22.3: Review-Regressionsskript bestanden, Cloud simuliert.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Projekt-Review-Regression mit simuliertem Cloud-Client erneut bestanden; reale Storage-API offen.
   - V22.0: Review-Regression mit echter lokaler Datei und simuliertem Cloud-Client; kein echter Storage-API-Lauf.
   - V21.9.1: Review-Wiedergabe und Fassungswechsel im Connected-Workflow-Test mit simuliertem Cloud-Client.
   - V21.9: Bestehender Projekt-Review-Regressionstest mit simulierten Daten bestanden.
   - V21.8: Review-/Publishing-Regression, keine echte Cloud-Wiedergabe.
   - V21.7: Review-Workflow mit simulierten Cloud-Daten erneut geprüft.
   - V21.6.1: Demo- und Connected-Workflow-Regression erneut bestanden (lokale Medien/simulierte Cloud).
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Review-Wiedergabe und Versionswechsel im simulierten Cloud-Browser; echte Storage-API offen.
55. [~] Im Projekt Review direkt zeitbezogene Wünsche, Änderungen, Kommentare, Musikvorschläge/Musikfreigaben und Schnittfreigaben erfassen — teilweise: V20.54 direkter Feedback-Einstieg, Schnittfreigabe auch bei Musikvorschlag sichtbar. Wunsch, Änderung, Kommentar, Musikvorschlag und Schnittfreigabe in simulierter Cloud gespeichert; Trennung der Fassungen geprüft. V20.54.1: individuelle Musikfreigaben pro Vorschlag und Schnittfassung, Rücknahme, Teamstatus, Versionsschutz und getrennte Schnittfreigaben implementiert; live SQL-Tests und simulierte Drei-Mitglieder-Browserprüfungen bestanden. Echte angemeldete Mehrbenutzertests offen.

   - V22.36: Zeitbezogenen Kommentar und Review-Feedback vom Nutzer bestätigt, Mehrbenutzer-/Freigabematrix offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Feedback/Antworten und Musikzustimmung im simulierten Review-Rückweg erneut geprüft.
   - V22.4: Review-Regression mit simulierten Cloud-Daten; echter Mehrbenutzerbetrieb offen.
   - V22.3: Review-Regressionsskript bestanden, Cloud simuliert; keine echte Mehrnutzerprüfung.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Review-Regression übernimmt alle fünf Feedbackarten, Antworten, Erledigt-Status und Musikfreigaben; realer Mehrbenutzerbetrieb offen.
   - V22.0: Review-Regression übernimmt fünf Feedbackarten, Antworten, Erledigt-Status und Musikfreigaben; kein realer Mehrbenutzerbetrieb.
   - V21.9.1: Feedback-Übernahme mit simulierten Cloud-Daten erneut geprüft; keine reale Mehrbenutzerprüfung.
   - V21.9: Bestehende Review-Regression bestanden; keine echte neue Freigabe.
   - V21.8: Connected Workflow im simulierten Cloud-Test erneut geprüft; keine neuen realen Stimmen.
   - V21.7: Feedbackarten und Musikfreigaben im simulierten Connected-Workflow erneut geprüft; kein echter Mehrbenutzertest.
   - V21.6.1: Feedbackarten, Antworten, Änderungsstatus und Musikvotes in Connected Workflow erneut simuliert geprüft; keine echten Mehrbenutzer.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: Review-/Musikfreigabe-Regressionen inkl. Konto-/Fassungsisolation mit simulierten Daten; 1 reales Mitglied.
56. [~] Veröffentlichte Schnittfassung mit exakt verknüpftem Schnittstand und zugehörigem Feedback wieder ins Schnittstudio übernehmen und weiterschneiden (keine stillschweigende Überschreibung). V20.55: zentraler Button und Einzelkommentar öffnen die gespeicherte verknüpfte Revision mit allen fünf Feedbackarten, Antworten, Änderungsstatus und Musikzustimmungen. Zeitmarken nur bei passender Timeline; nach Änderungen lesbare Referenz mit Aktualisierung. Rückkehr zur selben Videofassung ohne Überschreiben des lokalen Schnitts. Vor dem Öffnen Bestätigung und lokale Schnittdaten-Sicherung; Medien selbst nicht Bestandteil der Sicherung. Abbruch, fehlende Revision, geänderte Auswahl, parallele lokale Bearbeitung und Abruffehler lokal geprüft. Echte Cloud-Medien-Downloads, Mehrbenutzerbetrieb und automatisierte Export-Verknüpfung offen.

   - V22.36: Rückkehr mit Feedback ins Studio und richtige Version bestätigt; vollständige Mehrbenutzer- und Fehlerpfadabnahme offen.
   - V22.26: Team-Revisionsöffnung mit gemeinsamer Wiederherstellungssperre; Rückkehr zur selben Fassung unabhängig von Projektfilter. Kein realer Cloud-Download.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Connected Workflow lokal erneut bestanden.
   - V22.5: Connected Workflow mit zwei Revisionen und Schutzfällen erneut bestanden.
   - V22.4: Connected Workflow und Wiederherstellungsregression bestanden; echte Cloud-Downloads offen.
   - V22.3: Connected Workflow / Review-Regressionsskript bestanden, Cloud simuliert.
   - V22.2: Connected-Workflow-Regression bestanden vor letzter Proxy-Cadence-Korrektur.
   - V22.1: Exakte Revision, Feedback, Rückkehr und Schutz bei lokaler Änderung erneut geprüft; Cloud simuliert.
   - V22.0: Exakte Revision, Feedback, Rückkehr und Schutz bei lokaler Änderung erneut geprüft; Cloud simuliert.
   - V21.9.1: 12 Connected-Workflow-Fälle erneut bestanden; echtes Cloud-Nachladen ausstehend.
   - V21.9: Connected-Workflow-Regression und getrennte LUT-Snapshot-Wiederherstellung bestanden; reale Cloud-/Geräteprüfung ausstehend.
   - V21.8: Connected Workflow erneut bestanden; neue Farbparameter per Settings-Roundtrip/Undo erhalten, echter Cloud-Rückweg offen.
   - V21.7: Exakte Revision, Feedback, Race-Schutz, Zeitmarken und Rückkehr im simulierten Review-Workflow erneut geprüft.
   - V21.6.1: 13 Review-Logzeilen inkl. Abbruch/Rennen, exakter Revision, Feedback, Rückkehr und Abmelden bestanden; 13 Recoveryfälle erneut geprüft.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Connected-Workflow-Regression erneut erfolgreich mit simuliertem Cloud-Client.
   - V21.1: Gemeinsame Wiederherstellung verwendet Größen-, Pfad-, Dauer- und Auflösungsprüfung; fehlende Cloud-Originale nach lokalem Öffnen bei bestehender Anmeldung automatisch nachladen, sichtbare manuelle Wiederholung im Studio. Maximal 200 MiB angeforderte Originale pro Abruflauf; identische Referenzen werden einmalig geladen. Kontowechsel und lokale Änderungen während des Abrufs sperren Zuordnung. Kein Inhalts-Hash, keine lokalen Original-/Musikdateien in der Sicherung. Echte Cloud-API und Mehrbenutzertest offen.
   - Audit V20.58: Neu: 12 Workflow-Gruppen, Revisionen, Feedback, Sprung, Konflikt-/Abbruchschutz und Logout. Echte Originaldatei-Cloudübernahme offen.

Die direkte Veröffentlichung aus dem Studio bleibt unter 36 und 37/15 erhalten; kein separater Doppelpunkt. Alle Aufgaben 1–41 bleiben bestehen.

Meilensteine: Präsentation am 13.12.2026; Website-Integration erst danach und nach Freigabe. Keine zusätzlichen laufenden Kosten ohne Zustimmung.

## Testinfrastruktur

57. [~] Realitätsnahe automatisierte End-to-End-Testumgebung — teilweise: separater Playwright-Live-Test für zwei Konten, Upload, Cloud-Thumbnail, Wiedergabe und Kommentar vorbereitet; 7/7 Offline-Schutztests, sicherer Abbruch ohne Konfiguration. Noch kein separates Supabase-Testprojekt oder Testkonto angelegt. DNS/HTTPS-Zugriff aus aktueller Laufzeit blockiert. Echter Live-Lauf und CI-Anbindung offen; keine Produktionsänderungen.
   - V22.31: Neue reproduzierbare VM-Lifecycle- und Buildtests; beide echte Browseraufrufe administrativ blockiert, kein E2E-Nachweis.
   - V22.29: Reproduzierbare Tests der Export-/Wiederherstellungslogik, 8 reale Farbdateivarianten; Browserzugriff erneut blockiert, kein E2E-Nachweis. 
   - V22.28: Reproduzierbarer sechssekündiger MP4-Abnahmeclip und unabhängiger Prüfer, dokumentierte echte Browserblockade; kein E2E-Erfolg.
   - V22.26: 22 lokale Prüfaufrufe und unabhängige Referenz erfolgreich; Chromium-Navigation beider Dateien blockiert; kein E2E-Abschluss.
   - V22.25: 17 neue Node-Tests, 388 Wiederholungen, zusätzliche unabhängige FFV1/PCM-A/V-Referenz mit drei gemessenen Ereignisversätzen von 80 ms; kein Editor-End-to-End-Test.
   - V22.24: 355 bestehende Teilprüfungen nach Anpassung versions- und aufrufgebundener Prüfadapter wiederholt; 33 neu. Browsernavigation weiterhin blockiert. Keine Live-API-/Geräte-/CI-Freigabe.
   - V22.23: Browserversuch durchgeführt; beide Dateien mit ERR_BLOCKED_BY_ADMINISTRATOR blockiert; reproduzierbare Kern- und statische Integrationstests.
   - V22.22: 327/327 erreichbare Teilprüfungen; Browser-End-to-End weiterhin nicht ausführbar.
   - V22.21: 293 gezielte Teilprüfungen, 76 Syntaxprüfungen; keine vollständige Browser-/Cloud-Abnahme.
   - V22.20: Browserblocker erneut bestätigt; 28 Teilprüfungen (VM/Quellintegration), 236 Regressionen; kein kompletter End-to-End-Lauf.
   - V22.19: Erneuter Chromium-Navigationsversuch für Editor und Demo administrativ blockiert; 236 gezielte Teilprüfungen statt End-to-End-Abnahme.
   - V22.18: Browserversuch erneut ERR_BLOCKED_BY_ADMINISTRATOR; 24 neue Teiltests und 180 Regressionen statt End-to-End-Abnahme.
   - V22.17: 180/180 gezielte Teilprüfungen, davon 23 neu. Kein End-to-End-Browsernachweis.
   - V22.16: Browser erneut versucht, ERR_BLOCKED_BY_ADMINISTRATOR; 20 neue und 137 wiederholte Teilprüfungen.
   - V22.15: 137 gezielte Teilprüfungen (25 neu, 112 Regression); keine vollständige Browserprüfung.
   - V22.14: Geführte Abnahme mit zehn Stationen, Testprotokoll und unabhängiger Prüfsummenprüfung; keine Live-Teamprüfung.
   - V22.12: Browser-Testversuch reproduziert ERR_BLOCKED_BY_ADMINISTRATOR; keine Umgehung. Unabhängige Offline-Demo als Fallback.
   - V22.8: Zwei echte 4K-Proxy-Tonläufe, echte Browser-Bildverarbeitung mit simuliertem IDB, unabhängige FFmpeg-Dekodierung; kein echter Mehrtab-Test.
   - V22.7: Neue reale Browser-Renderfälle und simulierte Cache-Benachrichtigungen. Keine echte Cloud-/Mehrbenutzerprüfung.
   - V22.6: Browserprüfungen ohne Cloudzugriff; echte Geräte-/Cloudtests und abgebrochener 4K-Wiederholungstest offen.
   - V22.5: Browser- und Node-Tests mit tatsächlichen Mediendateien; kein angemeldeter Cloud-/WebCodecs-Hardwaretest.
   - V22.4: Neue reproduzierbare lokale MP4-Paket-, Langzeit- und Renderingtests, echte Geräte-/Cloud-E2E offen.
   - V22.3: Zwei echte lokal gerenderte 4K-Proxy-Testdateien unabhängig dekodiert; weiterhin keine echte Cloud-/Geräte-E2E-Freigabe.
   - V22.2: Browserprüfungen mit synthetischen Originalen und simuliertem IndexedDB; echte Geräte-/Cloud-Sitzungen weiterhin ausstehend.
   - V22.1: Neue Geräteprüfoption nativer MP4-Selbsttest, 48 gezielte Tests, 12 lokale Regressionen; reale GPU-/WebCodecs-/IDB-/Cloud-Prüfungen weiterhin offen. Zusätzlich 6 reale lokale Auto-Proxy-Prüfungen.
   - V22.0: Gerätediagnose mit lokal exportierbarem Bericht und Wiederholungsnachweis ergänzt; WebGL/WebCodecs/IndexedDB und Live-Cloud weiterhin nicht real verifiziert.
   - V21.9.1: Browser-WebGL-Kontexterstellung nicht verfügbar. Separater nativer Shader-Prüfstand vorhanden; echter WebGL-Gerätetest und Live-Cloud-E2E bleiben offen.
   - V21.9: Neue reproduzierbare Farbsuite; echter Download der DJI-LUTs DNS-blockiert; keine neue reale Cloud-Testumgebung.
   - V21.8: Browser-Testmaterial synthetisch und ein Ausschnitt des früheren Nutzerexports; Cloud/Storage simuliert, keine realen Kontentests.
   - V21.7: Browser-Testpaket erweitert; Cloud-Client/Storage simuliert, keine realen Konten oder dauerhafte Browsersitzung.
   - V21.6.1: Browserprüfungen mit direkt eingefügtem HTML und CDP-Touch; echte Cloud, dauerhaftes Browserprofil und Zweikontentest bleiben offen.
   - V21.5: Browserprüfungen mit lokaler Datei als set_content und simuliertem Cloud-Client; echter angemeldeter Mehrbenutzerbetrieb und IndexedDB-Neustart weiterhin ausstehend.
   - V21.4: Browser-Testpaket erweitert; echte angemeldete Cloud- und IndexedDB-Neustarttests weiterhin ausstehend.
   - V21.3: Native Persistenz über echten Browserneustart nicht nachgewiesen. Vorherige Navigationsbeschränkung nicht umgangen; Testinfrastruktur bleibt offen.
   - V21.2: Ausführbarer Test für echte IndexedDB-Persistenz über Chromium-Prozessneustarts vorbereitet. Navigation zu Test-Origin und direkter HTML-Datei durch Browser-Richtlinie blockiert. Keine Änderung der Umgebungssperren.
   - Audit V20.58: Blocker: getrenntes Testprojekt/Konten fehlen, Netzwerkzugang weiter nicht bestätigt; Offline-Testinfrastruktur vorhanden.

58. [~] Projektweite Feedbackübersicht in Team Cloud — V20.52.1 umgesetzt und mit simulierten Cloud-Daten geprüft: alle Originalclips des gewählten Projektordners, Kategorien, aufklappbare Beiträge mit Clip und Autor, Freigaben pro Clip, Schutz gegen verspätete Antworten und Suchfilter. Echte angemeldete Cloud-API noch nicht getestet; Projekt-Review-Schnittfassungen sind separat und nicht in dieser Statistik enthalten.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Vorheriger Status und historische Evidenz übernommen. Keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 8 Dashboard-Gruppen (Filter, Projektwechsel, verspätete Antwort, Freigaben). Echte Cloud-API offen.

59. [~] Kompakter Team-Review-Projekt-/Clipwähler — V20.52.2: Projektmenü mit Anzahl, aktive Karte mit Thumbnail und Uploader, einklappbare vollständige Clipliste. Projektfilter wechselt nicht ungefragt den aktiven Clip; 6 Bildschirmgrößen in beiden Zuständen, 8 Testgruppen und bisherige Dashboardregression bestanden. Echter Android-/Cloud-Test offen.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Status und bisherige Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.4: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.3: Status und bisherige Evidenz überprüft und übernommen; kein neuer gezielter Einzeltest dieses Punktes.
   - V22.2: Historischer Status und bisherige Nachweise erhalten; in dieser Version keine neue gezielte Einzelprüfung.
   - V22.1: Bisheriger Status und historische Nachweise unverändert; keine neue gezielte Einzelprüfung dieses Punktes.
   - V22.0: Status und bisherige Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9.1: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.9: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.8: Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.7: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung.
   - V21.6.1: Mobile Layoutregression, Projekt-Review-Workflow; Clipwähler nicht separat erneut vollständig getestet.
   - V21.5: Bisheriger Status und historische Evidenz übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - V21.4: Status und bisherige Evidenz unverändert übernommen; keine neue gezielte Einzelprüfung dieses Punktes.
   - Audit V20.58: Neu: 8 Clipwähler-Gruppen, 6 Bildschirmgrößen, dekodierte Thumbnails und Einzelmarkierung; echtes Android/Cloud offen.


## Aufgaben 60–66 (fortgeführt aus V22.4-R2)

60. [~] AVC B-Frames und HEVC-Demuxer
   - V22.8: HEVC-SPS-Analyse für 8/10 Bit mit B-Frames; keine native HEVC-Dekodierung.
   - V22.7: HEVC-Metadaten/Indexfälle erneut bestanden; kein neuer nativer Decoder-Nachweis.
   - V22.6: HEVC-Konfiguration, Bit-Tiefe und PTS-Reihenfolge auch bei B-Frames diagnostizierbar; komplexe native Dekodierung weiterhin gesperrt.
   - V22.5: HEVC hvc1/hev1 erkannt, hvc1-Konfiguration für lineare Samples; PTS/DTS von HEVC-B-Frames und AVC-B-Frames gegen FFprobe geprüft. Komplexe Edit-Listen, B-Frame-Decodierung, natives HEVC und 10 Bit offen.
   - Nutzen: DJI-Originale mit komplexen GOPs und H.265.
   - Abhängigkeit: Reale WebCodecs-Geräteprüfung.
   - Bezug zu bestehenden Aufgaben: 8, 13, 17, 22.
   - Abschlussnachweis: AVC mit B-Frames und HEVC-Testmaterial: Dekodierreihenfolge und Präsentationszeitstempel gegen FFprobe prüfen; native Geräteprüfung und sichere Rückfalllösung.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

61. [~] Variable und nichtganzzahlige Bildraten
   - V22.19: Rasterberechnung mit 30000/1001 synthetisch geprüft; keine neue VFR- oder native Exportfreigabe.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Acht CFR-Profile, 266 dekodierte Bilder; VFR/B-Frames weiter nur Analyse/Fallback.
   - V22.6: Sortierte Präsentationszeitstempel, min/max Bildabstände und doppelte PTS erfassbar; acht CFR-Bildraten erneut gerendert, keine originale VFR-Ausgabe.
   - V22.5: 23,976 / 29,97 / 59,94 als exakte Bruchraten; acht CFR-Proxys, 266 Bilder mit max. 0,5 ms Rasterabweichung. VFR-Zeitindex erkannt, weiterhin CFR-Raster, keine native variable Ausgabe und kein fraktionaler Ton-Test.
   - Nutzen: Originalzeitstempel ohne CFR-Annäherung.
   - Abhängigkeit: PTS/DTS-/Edit-List-Validierung.
   - Bezug zu bestehenden Aufgaben: 8, 9, 17, 38.
   - Abschlussnachweis: VFR sowie 23,976/29,97/59,94 FPS: Zeitstempel, Bildfolge und A/V-Synchronität gegen unabhängig dekodierte Referenzen prüfen.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

62. [~] Proxy-Cache nach Qualität und Bildrate versionieren
   - V22.11: Cache-Verbindung nach Fehler, Blockade, Timeout und Versionswechsel erneut öffnbar; kein Schema-/Profilwechsel.
   - V22.10: Explizite Bestätigung der Cache-Transaktion; fehlgeschlagene oder unklare Speicherung löscht den Render-Zwischenstand nicht.
   - V22.8: 26 Cache-/Bedienprüfungen, Cursor-Zugriff und Budgetprüfung; keine Engine-Key-Migration.
   - V22.7: 25 Cache-Fälle inkl. Benachrichtigungen; alte Profile bleiben kompatibel, unveränderte Ausgabe-Muxbytes nachgewiesen.
   - V22.6: Selektive Cache-Löschung mit Bestätigung und Konfliktprüfung; aktiver Sitzungsproxy bleibt erhalten. 12 Profilfälle erneut bestanden.
   - V22.5: Schema 3: SHA-256 + Engine v225 + Renderverfahren/360p/Bildratenwahl. Zwei reale Profile 25/30 desselben Originals in simuliertem IndexedDB; gezielte Neuerstellung, explizite Cache-Umschaltung und kein falscher Ersatz bei fehlendem Profil geprüft. Altbestand bleibt erhalten und zählt zum Budget; echte Persistenz offen.
   - Nutzen: Neugenerierung gezielt möglich.
   - Abhängigkeit: Cache-Migration und Persistenz.
   - Bezug zu bestehenden Aufgaben: 7, 8, 19, 20.
   - Abschlussnachweis: Cache-Schlüssel umfasst Originalfingerabdruck, Profil, Bildrate und Engine-Version; gezielte Neuerstellung, keine falsche Zuordnung; echte Persistenzprüfung.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

63. [~] Segmentweise Encodierung und Streaming-Mux
   - V22.8: Persistente Wiederaufnahme abgeschlossener Segmente, ein Slot; Bytegleichheit im Testdouble-Lauf, intermittierende Quellbildabweichung im separaten Sitzungs-Test.
   - V22.7: Integrierter segmentierter VP8-Bildpuffer (bis 2 s oder 4 MiB Schwelle), Cluster-Blob-Mux mit stückweiser Zeitstempelprüfung. 120-Bilder-Resume byteidentisch, 48 Bilder wiederverwendet; native Segmentsitzungen und persistenter Streaming-Sink offen. 61-s-Test: 1464 Bilder, 31 Segmente, 96 Bilder wiederverwendet, Zeitstempel max. 0.333 ms Abweichung.
   - V22.6: Schlüsselbildorientierter Plan mit Sample- und Bytebereichen; 61-s-Quelle vollständig auf sieben Bereiche / 1.464 Samples aufgeteilt. Kein segmentiertes Rendern/Muxen.
   - V22.5: Kein Streaming-Mux implementiert. Vorhandenes 120-s-/7.200-Bilder-Limit bleibt.
   - Nutzen: Längere Quellen, kleinerer Spitzenbedarf.
   - Abhängigkeit: Zeitstempel und Audio-Integrität.
   - Bezug zu bestehenden Aufgaben: 13, 16, 19.
   - Abschlussnachweis: Längere Testquellen segmentweise verarbeiten; lückenlose Zeitstempel, Audio-Integrität, Abbruchschutz und gemessene Speicherpeaks nachweisen.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

64. [~] Gerätespezifische Leistungsgrenzen
   - V22.14: Gerätediagnose übernimmt nur vollständige aktuelle Prüfberichte, keine Leistungsfreigabe ohne realen Gerätetest.
   - V22.12: Gerätediagnose zeigt korrekte Anzahl der geplanten Prüfgruppen und fehlende Ergebnisse; keine neuen Leistungsbenchmarks.
   - V22.8: Status und historische Nachweise unverändert übernommen; kein neuer individueller Abschlussnachweis.
   - V22.7: Kein neuer realer Akku-/Temperatur-/RAM-Nachweis.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Keine neue reale Akku-/Temperatur-/RAM-Messung; unverändert offen.
   - Nutzen: Akku, Temperatur und RAM schonen.
   - Abhängigkeit: Reale Diagnoseberichte.
   - Bezug zu bestehenden Aufgaben: 19, 22, 27, 29.
   - Abschlussnachweis: Leistungsprofile anhand realer Geräteberichte prüfen; Akku, Temperatur und RAM getrennt erfassen, Exportqualität nicht ungefragt verändern.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

65. [~] Offline-Audioencoding statt Echtzeit-Opus-Durchlauf
   - V22.25: Audio-zu-Audio-Referenz (Opus 80 ms, drei Fenster) wiederholt; zusätzliche unabhängige A/V-Referenz und QC-Export. Native Codec- und 4K-Exportfreigabe offen.
   - V22.24: Optionaler Equal-Power-Fade in Offline-Mix-Volumenkurve, Sample-Analyse nach Kompressor und konservativer Spitzenpegel −1 dBFS statt 0,98 linear (−0,175 dBFS). Tatsächliche Offline-Mix-Funktion mit Web-Audio-Testdouble geprüft. Native Browser-Encoder und fertige Exportdatei nicht freigegeben.
   - V22.23: Vorhandene Offline-Hüllkurvenfunktion statisch verifiziert und numerisch getestet; kein vollständiger Offline-Renderlauf.
   - V22.22: Gleiche lineare Fade-Formel für Zusatzspur-Vorschau und Offline-Pfad, 1.001 Hüllkurvenwerte abgeglichen; kein neuer Encoder-/Mux-Lauf.
   - V22.11: Audio-QC am Clipende verschärft; keine Änderung des Encoders. Echter nativer AudioEncoder-Test weiterhin offen.
   - V22.8: Optionaler nativer Opus-Encoder mit 20-ms-Raster, geprüfter OpusHead, Ressourcenfreigabe; frischer AudioContext im MediaRecorder-Fallback plus begrenzter Wiederholungsversuch; zwei echte 4K-Tonläufe grün. Nativer Encoder nur simuliert, keine vollständige Offline-Audio-Freigabe.
   - V22.7: Zwei 4K-Proxy-Tonläufe vom 40-ms-Schutz abgewiesen. Priorität: recorderfreie Offline-Opus-Kodierung/Startzeitstempel und wiederholte Lasttests. Bereits kodierter Opus-Remux bytegleich.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Separater Audio-Durchlauf und Qualitätsschutz erneut geprüft, aber keine native Offline-Audioencoding-Implementierung.
   - Nutzen: Kürzere Proxy-Erstellung mit Ton.
   - Abhängigkeit: Native AudioEncoder-Kompatibilität.
   - Bezug zu bestehenden Aufgaben: 10, 13, 17.
   - Abschlussnachweis: Offline-Audiokodierung mit echten unterstützten Encodern testen; Laufzeit, Pegel, Anfang/Ende und Synchronität gegen Referenz prüfen.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

66. [~] Cloud-/Geräte-Freigabematrix mit Belegen

   - V22.36: Gerätenachweise ausdrücklich dem am Screenshot ablesbaren V22.32 zugeordnet; keine Freigabe der neuen Laufzeit V22.36.
   - V22.31: Historische Abnahmebericht-Kompatibilität bis 22.31 erhalten und statisch geprüft; Offline-Demo identisch eingebettet und unabhängig dekodiert. Geräte- und Teamabnahme weiterhin offen.
   - V22.28: Geräte-/Abnahmeberichte bis V22.28 kompatibel, unveränderte Demo und konkreter Abnahmeplan; keine aktuelle Geräte- oder Teamfreigabe.
   - V22.26: Historische Berichte bis V22.26 kompatibel, Wartungsbereich und ausgeblendete Diagnose unverändert. Separate Offline-Demo dekodierbar; keine neue Freigabe.
   - V22.25: Freigabestand unverändert; historische Berichtsformate bis V22.25 unterstützt. Demo bytegleich, 96 Frames und 192.000 Samples; konkrete Präsentationscheckliste im Bericht.
   - V22.22: Geräte-/Abnahmeberichtkompatibilität bis V22.22 erweitert; keine Produktionsfreigabe.
   - V22.21: Geräte- und Abnahmebericht-Validatoren für V22.21 erweitert, alte Versionen weiterhin unterstützt; Live-Freigaben unverändert.
   - V22.20: Geräte- und Abnahmeberichtschema auf V22.20 erweitert, frühere Versionen erhalten; keine neue Produktionsfreigabe.
   - V22.19: Geräte- und Abnahmebericht-Validierung auf V22.19 erweitert, historische Versionen weiter akzeptiert; keine Produktionsfreigabe.
   - V22.18: Geräteberichte bis V22.18 und historische V22.17-Abnahmeberichte weiterhin akzeptiert; keine neue Produktionsfreigabe.
   - V22.17: Keine Geräte-/Team-Freigabe; Abnahmematrix und historische Berichtsformate erhalten, V22.16-Berichte kompatibel.
   - V22.16: Abnahme weiterhin manuell/automatisch getrennt; V22.15-Berichte als historische Nachweise weiterhin importierbar.
   - V22.15: Persistente Abnahme und historischer Import mit SHA-256, Schema- und Entscheidungskontrolle. Keine automatische Gerätefreigabe. Frühere manuelle Bestätigungen werden als eingeschränkt übernommen.
   - V22.14: Getrennte lokale und Team-Abnahmematrix; manuelle Selbstbestätigungen deutlich gekennzeichnet; SHA-256 optional, keine digitale Signatur.
   - V22.12: Abnahmeplan für den 13.12. mit isolierter Offline-Demo und überprüfbaren Berichten. Präsentations-/Produktionsfreigabe offen.
   - V22.11: Freigabematrix im Testbericht. Präsentationsfreigabe bleibt offen; lokal realer Gerätetest erforderlich.
   - V22.8: Realer IndexedDB-Zugriff verweigert, WebCodecs-Audio nicht verfügbar; alle Freigabeblocker bleiben offen.
   - V22.7: Geräte- und Live-Freigabematrix weiterhin offen.
   - V22.6: Status und historische Nachweise unverändert übernommen; in dieser Version kein neuer individueller Abschlussnachweis.
   - V22.5: Keine neue reale Freigabeprüfung; die vorhandenen Diagnose- und Präsentationstests bleiben Basis.
   - Nutzen: Masterliste I gezielt abschließen.
   - Abhängigkeit: Echte Testkonten und Geräte.
   - Bezug zu bestehenden Aufgaben: 18, 21, 22, 26, 57.
   - Abschlussnachweis: Eine gemeinsame Freigabematrix mit Geräte-, Browser-, Login-, Storage- und Mehrbenutzernachweisen pflegen; fehlende Prüfungen klar markieren.
   - Stand: neu aufgenommen; noch kein eigener Abschlussnachweis.

## Aufgaben 67–68 (direkt in V22.5 ergänzt)

67. [x] Robustheit und Fuzz-Tests des Medien-Demuxers
   - V22.30: Abschluss im strukturellen Demuxer-Testumfang: 108 gezielt fehlerhafte AVC/HEVC-Dateivarianten (alle ohne lineare Indexfreigabe; zuvor 38 indexierbar), 3.000 deterministische Zufallsmutationen (943 abgelehnt, 454 Metadaten ohne linearen Index, 1.603 strukturell indexierbar), 2.057 unabhängige Invariantenprüfungen, feste Parsergrenzen und Ressourcenmessung im Node-Prozess. Gültige lineare AVC/HEVC-Referenzen mit 48 Paketen exakt gegen FFprobe (Offset, Größe, Schlüsselbild, Zeitstempel im Mikrosekundenraster) und unveränderte 4K-Referenz. Keine Freigabe beliebiger beschädigter Nutzdaten oder nativer Browserdekodierung. Native Integration bleibt in 17/22/60/68 offen.
   - V22.8: HEVC-SPS-Grenzprüfungen inkl. verkürztem hvcC; keine erneute 300-Dateien-Fuzz-Serie.
   - V22.7: 19 Robustheitsfälle, 300 Mutationen (169 abgelehnt/63 ohne native Sequenz/68 indexierbar) und 36 Indexfälle erneut bestanden; zusätzlich abgeschnittener AVC-SPS abgewiesen.
   - V22.6: 19 gezielte Fälle inkl. 300 deterministischer Mutationen: 169 abgelehnt, 63 ohne native Sequenz, 68 weiterhin indexierbar; 36 Referenzfälle bestanden. Weiterer Fuzz-Korpus und native Integration offen.
   - Nutzen: Fehlerhafte, abgeschnittene, verschachtelte oder manipulierte MP4-Dateien sicher ablehnen, ohne Hänger oder unnötige Ressourcenbelegung.
   - Bezug: 16, 19, 25, 26, 60, 61.
   - Abschlussnachweis: Mutierte Boxgrößen, Sampletabellen, Zeitstempel, Offsets, Edit-Listen und Zufallskorpus; begrenzte Zeit/Speicher, keine falsche native Eignungsfreigabe; gültige Referenzdateien unverändert.
   - Stand: neu; einzelne Bounds-/Fragmenttests vorhanden, kein umfassender Fuzz-Test.

68. [~] Unabhängige Medien-Dateidiagnose vor Import
   - V22.29: Farbanzeige unterscheidet Widerspruch, unvollständige und ungültige SPS-Signale; Range-Widerspruch auch ohne vollständige VUI-Angabe sichtbar. UI statisch integriert, reale Geräteprüfung noch offen. 
   - V22.8: HEVC-SPS-Ausgabe im bestehenden Datei-Diagnosepfad erweitert.
   - V22.7: Unabhängige Diagnose um AVC-SPS-Farbwerte und Vergleich ergänzt; 18 Diagnosefälle, echter AVC-Containerkonflikt im Engine-Test.
   - V22.6: Unabhängiger Dateiwähler und Berichtsexport; 18 Browserfälle inkl. gültiger/limitierter Dateien und unverändertem Schnitt. HEVC-Bittiefe und Containerfarbwerte; SPS-Farbwerte und reale Geräte bleiben offen.
   - Nutzen: Auch nicht im Browser abspielbare DJI-Originale analysieren, ohne sie erst in den Schnitt importieren zu müssen.
   - Bezug: 8, 17, 22, 60, 61, 66.
   - Abschlussnachweis: Diagnose per separater Dateiauswahl, Container, Codec-Konfiguration, Bit-Tiefe, Farbsignalisierung, Zeitstruktur und native Fähigkeiten transparent ausweisen; unterstützte und nicht unterstützte Dateien testen, kein Eingriff in Projekte.
   - Stand: neu; V22.5 analysiert zunächst nur bereits importierte Videos.

## Aufgaben 69–70 (direkt in V22.6 ergänzt)

69. [x] Abgleich von Container- und Bitstream-Farbsignalisierung

   - V22.41: Zusätzliche Container-Farbdatenprüfung an synthetischem Mux und alten echten Exports; Farbtreue weiterhin offen.
   - V22.29: Abschluss im ausdrücklich definierten Metadatenumfang: AVC 8 Bit BT.709 und HEVC 10 Bit BT.2020/HLG mit je vier Container-Varianten (übereinstimmend, widersprüchlich, nicht spezifiziert, nicht vorhanden); Rohbitstream unabhängig per FFprobe bestätigt und je Variante byteidentisch, 12 Frames je Datei dekodiert. 13 gezielte Prüfungen inkl. Matrix 0 und Range-Konflikt; Diagnose zeigt Konflikte ohne Tone-Mapping. Physische UI-/Decoderabnahme bleibt in 22/60/68, keine Produktionsfreigabe. 
   - V22.8: HEVC-SPS 8/10 Bit, BT.2020/HLG 9/18/9 anhand FFprobe bestätigt; unbekannte Containerfarben ergeben Teilvergleich statt Fehlalarm. Keine automatische HDR-Umwandlung.
   - V22.7: AVC-SPS/VUI-Parser mit Bounds/Exp-Golomb-Limits, Vergleich bekannter Containerfelder, explizite Konfliktanzeige. BT.709 und manipuliertes nclx gegen FFprobe-Referenz geprüft; HEVC-SPS ausdrücklich unsupported. Keine automatische Farbkorrektur.
   - Befund: Synthetisches HEVC-Main10-Original mit BT.2020/HLG im Bitstream laut FFprobe, aber nclx-Primärfarben und Transfer im Container auf 2 (nicht spezifiziert). Keine automatische Farbkonvertierung.
   - Bezug: 8, 17, 22, 60, 68.
   - Abschlussnachweis: SPS/VUI-Analyse von AVC und HEVC, explizite Konfliktanzeige, Testkorpus mit fehlenden und widersprüchlichen Farbangaben; kein ungefragtes Tone-Mapping.

70. [~] Tabübergreifende Proxy-Cache-Kohärenz und Konfliktmanagement
   - V22.15: Web-Locks-Schutz für zwei lokale Wiederherstellungseinstiege, nicht für den Proxy-Cache oder ältere Versionen; tatsächlicher Mehrtab-Test offen.
   - V22.12: Revisions-/Manifestwechsel oder Löschung zwischen lesender Prüfung und Nachprüfung werden erkannt (Testdouble).
   - V22.11: Simulierte Blockade, verspätete Antwort und Versionswechsel geprüft; echte konkurrierende Tabs offen.
   - V22.10: Revisionskonflikt bei Abschluss getestet (Testdouble); keine echten Mehrtabtests.
   - V22.8: Vergleich-und-Schreib-Schutz des separaten Checkpoint-Slots und simulierte veraltete Löschung; echte Mehrtab-Transaktionen offen.
   - V22.7: BroadcastChannel nach erfolgreichen Cache-Transaktionen, Listen-Refresh bei Sichtbarkeit, aktive Proxys unverändert. Simulierte Commit-/Abort-/Empfangsfälle bestanden; echter Zweitab-IDB-Test offen.
   - Befund: Einzelnes Löschen vergleicht Digest und Erstellungszeit in einer Transaktion. Cache-Listen anderer Tabs bleiben jedoch ohne gemeinsame Änderungsbenachrichtigung potenziell veraltet.
   - Bezug: 19, 20, 26, 62, 66.
   - Abschlussnachweis: Echte gleichzeitige IndexedDB-Transaktionen in zwei Tabs, Aktualisierung der Listen, kein Löschen fremd geänderter Einträge, Schutz aktiver Sitzungsproxys.

## Aufgaben 71–72 (direkt in V22.7 ergänzt)

71. [~] Persistente Render-Zwischenstände und sichere Auftragswiederaufnahme
   - V22.15: Wiederherstellungs-Sperrprüfung nach Sperrenerwerb, keine neue Render-Wiederaufnahmeprüfung.
   - V22.14: Lokale Schnittstand-Wiederherstellung geschützt, keine erneute echte Render-Wiederaufnahme.
   - V22.12: Optionaler lesender Checkpoint-Test, keine Wiederaufnahme-/Speicheraktion; 30 echte VP8-Pakete extern erzeugt, Integritätsprüfung simulierte DB.
   - V22.11: Checkpoint bleibt bei negativem oder fehlendem Metadaten-Refresh-Acknowledgement erhalten; wiederholbarer Datenbankzugriff und 30 VP8-Pakete bytegenau rekonstruiert. Keine echte IDB-Persistenz.
   - V22.10: Checkpoint-Abschluss an Erfolg der Proxy-Speicherung gebunden; sieben Abschluss-Logiktests sowie sieben Speicherlogiktests bestanden.
   - V22.8: Opt-in, ein lokaler 96-MiB-Slot mit Original-SHA-256, Profil, Version, Segment-Prüfsummen und Revisionsschutz; 13 Testdouble-Fälle, neue Objekt-URL und Sitzungszustand geleert, 48/120 wiederverwendet, bytegleich. Echte Browserneustarts, Speicherverdrängung, Mehrtab-Verhalten und vollständiger Manifest-Hash offen (74).
   - V22.7: Sitzungsspool bereits implementiert und geprüft; nach Browserneustart nicht persistent.
   - Nutzen: Lange Proxy-Aufträge nach Absturz, Gerätewechsel oder Tab-Schließen fortsetzen, ohne bereits gerenderte Segmente zu verlieren.
   - Bezug: 7, 19, 20, 26, 62, 63, 70.
   - Abschlussnachweis: Transaktionale, quotenbegrenzte, versionierte Checkpoints mit Original- und Profilfingerabdruck; Prüfsummen für Segmente; Abbruch-/Neustart-/Quoten-/Mehrtabtests; sichere Löschung, kein Zugriff auf private Cloud-Originale ohne Anmeldung.

72. [~] Metadatenindex für speicherschonende Proxy-Cache-Verwaltung
   - V22.11: Manueller Cache-Neutest; explizite Erfolgsmeldung für Metadaten-Refresh. Kein neuer Metadaten-Store.
   - V22.8: Cursorbasierte Metadatenprojektion und Budgetprüfung statt getAll, 26 Cache-Fälle mit Cursor-Testdouble bestanden. Kein separater transaktionaler Metadaten-Store, keine reale RAM-/Mehrtab-Messung.
   - Befund V22.7: Cache-Übersicht und Budgetprüfung nutzen getAll() über vollständige Cache-Datensätze einschließlich Blob-Referenzen.
   - Nutzen: Metadatenlisten und Quotenprüfung ohne Zugriff auf sämtliche gespeicherte Medien-Blobs.
   - Bezug: 19, 20, 62, 70, 71.
   - Abschlussnachweis: Transaktional synchronisierter Metadatenindex, migrations- und fehlertolerante Budgetprüfung, Messvergleich bei umfangreichen Cache-Beständen, Integritäts- und Mehrtabtests.

## Aufgaben 73–74 (direkt in V22.8 ergänzt)

73. [~] Verifizierte Quellbildposition und deterministische Proxy-Bildfolge
   - V22.22: Anzeige der Zielzeit-Abweichung zum Export-Raster, nicht mit tatsächlicher Quellbild- oder Audiogenauigkeit gleichzusetzen.
   - V22.20: Zeitindex- und Grenztests wiederholt; tatsächliche Quellbildgenauigkeit nach Edit und Export bleibt offen.
   - V22.19: Gemeinsame präzise Clip-Zuordnung für Vorschau und Exportindex, Grenzwerte geprüft; kein tatsächlicher Quellbildinhalt-Nachweis und keine Proxy-Freigabe.
   - V22.12: 30/30 4K-Indexzeitstempel erneut abgeglichen (0 µs im Referenzraster); echter Originalbild-/Proxy-Abgleich bleibt offen.
   - V22.11: 30/30 reale 4K-MP4-Indexzeitstempel gegen FFprobe, max. 0 µs Abweichung. Kein Editor-Pixel-/Rendervergleich; Ereignis-Listener bei Timeout bereinigt.
   - V22.10: V22.9 enthält Quellbild-Zeitstempelbestätigung; in V22.10 nicht erneut mit Medien getestet.
   - Befund V22.8: Zwei Sitzungs-Wiederaufnahmeläufe nicht byteidentisch. Unabhängiger FFmpeg-Vergleich der zweiten Wiederholung: 119/120 dekodierte Bilder identisch; beim letzten Bild (Index 119) des ununterbrochenen Laufs beste Übereinstimmung mit Quellbild 118, beim wiederaufgenommenen Lauf mit Quellbild 119. Bisherige Stichproben-QC bestätigte beide Ergebnisse.
   - Nutzen: Zeitstempel allein bestätigen nicht, dass die tatsächlich angezeigte Bildfläche aktualisiert wurde. Verhindert duplizierte/fehlende Quellbilder auch bei hoher Last.
   - Bezug: 8, 9, 13, 26, 60, 61, 63, 71.
   - Abschlussnachweis: Bestätigung des dekodierten Quellbildzeitpunkts bzw. sichere Decoderstrategie, begrenzte Wiederholungen und Ablehnung bei ungeklärter Bildposition; unabhängiger Vergleich sämtlicher Bilder bei CFR, 4K, Randbildern, Abbruch/Wiederaufnahme, mehreren Wiederholungen und Last; VFR separat.

74. [~] Vollständige Integritätsprüfung des Render-Checkpoint-Manifests
   - V22.12: Manifest-/Segmentprüfung im Diagnosepfad; fehlender, geänderter und beschädigter Slot sowie Abbruch und ungültige Identität getestet. Kein Originalhash-Abgleich ohne Originaldatei.
   - V22.11: Manifest-/Segment-/Offset-/Signatur-/Quellen-/Schema-Negativtests mit externen VP8-Daten erfolgreich. Echter IDB-Neustart offen.
   - V22.10: V22.9 enthält Manifest-Hash; in V22.10 nicht erneut mit echten Checkpoints getestet.
   - Befund V22.8: Original und Segment-Blobs sind gehasht, Offsettabellen und Stichprobensignaturen strukturell validiert, aber kein gemeinsamer Manifest-Fingerabdruck. Ein einzelner lokaler Slot mit CAS schützt vor veralteten Änderungen.
   - Nutzen: Zuordnung, Reihenfolge, Offsettabellen, Signaturen, Renderprofil und Segmenthashes auch bei beschädigten Metadaten gemeinsam überprüfen; keine Behauptung eines Schutzes gegen absichtliche Manipulation durch lokalen Code.
   - Bezug: 7, 19, 20, 26, 63, 70, 71, 72.
   - Abschlussnachweis: Versioniertes kanonisches Manifest mit Digest, sichere Migration oder Ablehnung alter Slots, Tests für beschädigte Reihenfolge, Offset-/Signaturänderung, Grenzwerte und unterbrochene Transaktionen; realer IDB-Neustarttest.

## Neue Master-Aufgaben V22.23 (75–77)

75. [~] Kontrollierte Audio-Crossfades in Zusatzspuren

   - V22.41: Split bewahrt äußere Blenden, Schnitt in überlappender Blende/Keyframes abgelehnt; echte Crossfade-Abnahme offen.

   - V22.36: A3/A4-Import, Mixer, Mute/Solo/Pan/EQ und Fade-Presets laut Nutzer erfolgreich; gleicher Spur Überlappung reproduziert und behoben; Crossfade-Hör-/Exporttest nicht abgeschlossen.
   - V22.24: Equal-Power optional (Standard bleibt linear), getrennte persistente Ein-/Ausgangskurven. Mixer-Mute/Solo/Nullpegel zusätzlich geprüft. Bei synchronem Fehler werden Werte und Feldpräsenz wiederhergestellt. 1.001 Hüllkurvenpositionen, tatsächliche Normalisierung/Validierung/Undo/Redo im VM-Testdouble. Echter Crossfade-Hörtest und unabhängiger Exportpegel bleiben offen.
   - Neu V22.23: lineare Ein-/Ausblende für bereits bestehende A3/A4-Überlappung (30–10.000 ms). Keine Verschiebung, kein Trimmen, keine Änderungen an Originalen, Keyframes oder anderen Spuren. Sperren, deaktivierte Spuren, dritte überlappende Clips und kollidierende Gegenblenden werden abgewiesen. Kern-Commit und synchroner Rollback getestet; tatsächliche Historienintegration nur statisch geprüft.
   - Abschluss: echte Browserbedienung, Undo/Redo und unabhängiger Audioexport mit gemessenen Übergangspegeln; ggf. Equal-Power-Option getrennt prüfen. Bezug: 8, 10, 65.

76. [~] Rhythmusnavigation, Metronom und transparente Rasterdiagnostik
   - V22.25: Tempo-Kandidaten anhand starker Impulse und Rasterbelegung, Mindestabstand 12 Prozentpunkte, Mehrdeutigkeitsanzeige und wiederkehrende Vierer-Akzente ohne Downbeat-Behauptung. Manuelle Auswahl invalidiert Vorschläge. Hör- und Geräteabnahme bleibt offen.
   - V22.24: Referenz-JSON mit unabhängig annotiertem Zeitbereich und Beat-Zeiten, geordnete 1:1-Treffer innerhalb ±70 ms, Precision/Recall/F1 und Timing. Halbe/doppelte Tempo-Alternativen werden bewertet, nicht automatisch angewandt; vorhandene ½/2×-Buttons verwenden dieselbe Rundungslogik. Metronom unverändert. Hör-/Geräteprüfung offen.
   - Neu V22.23: vorheriger/nächster Beat-Zielpunkt, acht akzentuierte Metronom-Klicks über getrennten AudioContext (keine Wiedergabe- oder Export-Synchronisation), Onset/Raster-Residuen (Median, P95, 45-ms-Anteil) und Quellraster/Bildraster-Abweichung. Numerische und statische Integrationsprüfungen bestanden.
   - Abschluss: reale Browser-/Gerätebedienung, Hörtest, Lebenszyklusprüfung und validierte Anzeige bei realen Projekten. Bezug: 8, 22, 26, 30.

77. [~] Unabhängiger Referenzkorpus für musikalische Beat- und Downbeat-Qualität
   - V22.25: 174-BPM-Referenz nun automatisch 174,0175 BPM, 32/32 Treffer, F1 1,0 (vorher 87,0586 BPM, 16/32, F1 0,667). 90/140 unverändert. Reale Musik, Tempoänderungen und Downbeat-Annotationen bleiben offen.
   - V22.24: Status von [ ] auf [~]: reproduzierbares Referenzvergleichsverfahren als Teilimplementierung, drei unabhängig erzeugte synthetische perkussive Stücke mit Ground Truth (90, 140, 174 BPM). 90/140: F1 1,0; 174: Detektor 87,06 BPM, F1 0,667; bewusst wählbare 174,1-BPM-Alternative F1 1,0. Dies ist ein reproduzierbarer Half-Time-Fehler, keine automatische Behebung. Reale lizenzierte/selbst erstellte Musik, Tempoänderungen, Downbeat-Annotationen und Korpusabschluss fehlen weiterhin.
   - Neu V22.23: reale lizenzierte oder eigene Musikreferenzen mit unabhängig annotierten Beat-Zeitpunkten, Tempoänderungen, Offbeats und schwierigen DnB-/Dubstep-Rhythmen zusammenstellen; Precision/Recall und Timingabweichung je Titel messen. Synthetische Impulstests sind keine Erfüllung dieser Aufgabe.
   - Abschluss: dokumentierter Korpus mit Ground Truth, reproduzierbarer Vergleich und Fehlerklassen. Bezug: 76, 26, 57.

## Entwicklungshistorie (frühere Regeln sind historische Dokumentation)

## V20.54 – Entwicklungsstand
59 Aufgaben erhalten, 21 im bisherigen Testumfang erledigt. Punkte 54 und 55 weiterentwickelt. Nächster Schritt: separate Musikfreigaben (V20.54.1), anschließend V20.55 Studio–Review-Rückweg inklusive verknüpfter Revision und Feedback. Keine Datenbank- oder Website-Änderung.

## V20.54.1 – Music Approval
59 Aufgaben erhalten, 21 im bisherigen Testumfang erledigt. Punkt 55 weiterentwickelt, bleibt bis zum echten Mehrbenutzertest teilweise. Neue Tabelle pf_music_approvals mit RLS, eigener Freigabe/Rücknahme und revisionsgebundenen Zustimmungen; bei bearbeitetem Musikvorschlag alte Zustimmungen nicht mehr sichtbar oder gültig. 11 live SQL-Prüfungen im Rollback, 7 neue UI-Testgruppen, 10 bestehende Review-Testgruppen, 24 Layout-Kombinationen, 11 Paginierungsprüfungen und 30/30 Exportframes bestanden. Noch ein registriertes Teammitglied. Website unverändert. Nächster Schritt V20.55 – Studio & Review Connected Workflow (56, 36, 15/37); danach Autosave.

## V20.55 – Connected Workflow
59 Aufgaben erhalten, 21 im bisherigen Testumfang erledigt. Punkt 56 weiterentwickelt, bleibt bis zum echten Cloud-/Mehrbenutzertest teilweise. 12 neue funktionale Testgruppen, 4 zusätzliche Bildschirmgrößen, 61 Syntaxprüfungen, 24 Layout-Kombinationen, 11 Paginierungsprüfungen und 30/30 VP8-Exportframes bestanden. Review-/Musikfreigabe-Regression bestanden. Keine Datenbankmigration oder Website-Änderung. Nächster Schritt V20.56: Autosave, exakte automatische Export-Versionszuordnung, vereinfachte Veröffentlichung (15, 36, 37, 41).

## V20.56 – Smart Save & Publishing
59 Aufgaben erhalten, 21 im bisherigen Testumfang erledigt. Punkte 15/37, 36 und 41 weiterentwickelt, wegen fehlender echter Browser-Cloud-End-to-End-Tests weiterhin teilweise. Die Version nutzt bestehende Supabase-Tabellen und Constraints, keine Migration, keine Website-Änderung. Nächster Schritt V20.57: Architektur/Performance, Export-Stabilität und technische Werkzeugkette.

## V20.57 – Architecture & Performance
59 Aufgaben erhalten, 21 im bisherigen Testumfang erledigt. 3.000-Clip-Zeitberechnung 172,15 → 11,95 ms pro 100 Durchläufe; Vorschau-Textmutationen 120 → 10, sichtbarer 400-Clip-Neuaufbau 81,5 → 81,7 ms (kein Gewinn). Byteidentische WebM-Exporte und reduzierter Mux-Kopierspeicher, 62 Syntaxprüfungen und sechs Regressionstestskripte sowie Ton-/Stress-Test bestanden. Quellcode-Build verifiziert. Keine Datenbankmigration und keine Website-Veröffentlichung. Nächster Schritt V20.58 – System Audit.

## V20.58 – Full System Audit
Zwei Snapshot-Fehlerpfade korrigiert, Statusinitialisierung präzisiert. 13 vorhandene Browser-Skripte nach drei Wiederholungen und ein neuer Fehlertest erfolgreich. Live-Datenbank-Audit ohne bleibende Änderungen. V21.0 als Präsentationskandidat möglich, nicht als Produktionsfreigabe.


## V21.0 – Presentation Edition (08.12.2026)
Präsentationskandidat für 13.12.2026, keine Produktionsfreigabe. Alle 59 Aufgaben und bisherigen Status bleiben erhalten (21 erledigt im bisherigen Teiltestumfang, 38 offen/teilweise). Keine automatische Hochstufung durch Vorführsimulation. Relevanz insbesondere Punkte 6, 22, 27, 28, 33, 34, 57, 59: neuer mobil erreichbarer Start-/Hilfebereich, Rolleneinstieg und Offline-Demo; 6 Viewports für Einführungsdialog/Demo und 24 bestehende Layoutkombinationen. Bestehende Präsentationsvorschau bleibt erhalten. Testmaterial ist synthetisch und keine Produktionsaufnahme. Offline-Demo ist in einem iframe ohne Same-Origin-Zugriff isoliert, alle Demo-Aktionen ausschließlich im flüchtigen Zustand; Cloud-Funktionen darin sind ausdrücklich simuliert. 14 bestehende Browser-Testskripte bestanden, 9 neue Präsentations-Testgruppen bestanden; 63 nichtleere Scripts Syntaxprüfung, 8 isolierte Upload- und 11 Paginierungsfälle. Die ersten sieben neuen Testgruppen waren beim ersten Lauf erfolgreich; Schließen des Dialogs erforderte im Test eine explizite Wartebedingung auf das asynchrone close-Ereignis. Nach Korrektur des Tests alle neun erfolgreich wiederholt, auch mit finalem Testmaterial. Keine neue Live-Cloud-Prüfung, keine Datenbank- oder Website-Änderung. Vor der Präsentation reale Android-/Desktop- und Login-/Storage-/Team-Tests gemäß Vorführleitfaden. Vor Produktivfreigabe weiterhin alle offenen Aufgaben gemäß V20.58.

## V21.1 – Presentation Polish & Reliability
59 Aufgaben erhalten, 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise. Fokus: zuverlässige lokale Sicherung, Schutz bei Wiederherstellung, Nachladen fehlender referenzierter Cloud-Videos und Statusanzeige. 15/15 bestehende Testskripte bestanden; danach finaler Textfeinschliff, 13/13 neue Fälle und UI-/Präsentationstests erneut bestanden. Keine Migration und keine Produktions-/Website-Änderung. Vor der Produktionsfreigabe weiterhin reale Cloud- und Gerätetests, getrenntes Testprojekt, dauerhafte Browserspeicherung und weitere Performance-/Sicherheitsaufgaben erforderlich.

## V21.2 — Abschluss
Alle 59 IDs erhalten; 21 abgehakt im bisherigen Testumfang, 38 offen/teilweise. Keine Änderung der Datenbank oder Website. Cache-Budget ist eine Anwendungsgrenze, keine Zusage des Browsers. Originaldateien extern behalten.

## V21.3 – Advanced Storage & Audio Recovery
Alle 59 Aufgaben unverändert nummeriert, 21 im bisherigen Teiltestumfang abgehakt, 38 offen/teilweise. Keine produktive Cloud- oder Website-Änderung. Ältere Editor-Versionen können neue und zusammengeführte Cache-Referenzen nicht zuverlässig lesen. Originaldateien extern behalten.

## V21.4 – Abschluss
59/59 IDs einzeln fortgeführt; 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise. Kein zusätzlicher Haken ohne ausreichende Evidenz. Keine Migration und keine Website-Veröffentlichung.

## V21.5 – Abschluss
Alle 59 Aufgaben fortgeführt, 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise. Keine zusätzlichen Haken. Neue Performance-Messung gilt für verdichtete Timeline-Anzeige; kein Nachweis von 10× Exportgeschwindigkeit. Tests lokal mit Chromium und simulierten Cloud-/Storage-Daten. Keine Datenbankmigration und keine Website-Veröffentlichung.

## V21.6 / V21.6.1 – Abschluss
V21.6: Bildraster, begrenztes Snapping, Erhalt von Clip-ID und Quellmarker-Zuordnung beim Teilen, Zusatzspur-Nudges, Tastatur-/Undo/Redo-Schutz. V21.6.1: einheitliche Versionslabels und erweiterte Prüfung. 65/65 Syntax, 22/22 Präzisionsfälle, 11/11 Touch-/Branding-Prüfungen, 14/14 abschließende Skripte im beschriebenen Umfang; 30/30 Einzel-, 60/60 Impuls-, 60/60 Mehrspur-Bilder, 61 dekodierte Bilder mit Ton. 70 ms und 10 ms gemessener AV-Versatz bei zwei Läufen; Stabilisierung offen. Keine neuen Haken, keine Produktionsfreigabe. Datenbank/Website unverändert. Nächster Schritt: reproduzierbare AV-Synchronität, echter Geräte- und Freigabecheck.

## V21.7 – Abschluss
Alle 59 Aufgaben einzeln fortgeführt; 21 im bisherigen Teiltestumfang abgehakt, 38 offen/teilweise. Fünf VP8/Opus-Impulsexporte je Version, davon je zwei unter künstlicher JS-Last. V21.7: 8/10 Impulse mit 5 ms, 2/10 mit 15 ms; Median 5 ms. Die frühere 70-ms-Abweichung wurde in der Vergleichsserie nicht reproduziert. Kein pauschaler Synchronitätsnachweis. 15 neue Audiofälle, 14 Regressionsskripte nach UI-Wiederholung, 65/65 Syntax. Keine Migration und keine Website-Veröffentlichung. Native Encoder, reale Geräte, Cloud-Mehrbenutzerbetrieb, dauerhafte Browserspeicherung und längere Lastprüfungen offen.


## V21.8 – Abschluss
Alle 59 Aufgaben individuell fortgeschrieben. 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise. Zwei optionale SDR-Tonwertregler, zwei neue Presets, Original/Grading-Histogramm und optionale weiche Lichtblenden. 19 Farbprüfungen, 12 Regressionsskripte, weitere reale Renderprüfungen. Vergleich an synthetischen Testmustern und einem Ausschnitt eines zuvor bereitgestellten Smartphone-Exports; keine Wiederherstellung verlorener Sensordetails. Kein neues Live-Cloud-Audit, keine Migration, keine Produktionsfreigabe.


## V21.9.1 – Abschluss (09.12.2026)

WebGL2-LUT-Engine mit CPU-Rückfall implementiert. Native OpenGL ES 3.2/Mesa llvmpipe-Softwareprüfung: 4 LUT-Raster, maximal 1 RGB-Stufe Abweichung, Alphakanal exakt. Kein WebGL2-Kontext im Chromium; reale GPU-Beschleunigung und deren Speicherspitzen nicht verifiziert. Alle 59 Aufgaben und bisherigen Status bleiben erhalten. Keine Änderung der Cloud oder Website.


## V22.2 – Abschluss (09.12.2026)
59 IDs einzeln fortgeführt; 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise. Keine neuen Haken. Vollständige Inhaltsfingerabdrücke (SHA-256), sichere Cache-Zuordnung und Desktop-Docking. Alte Cache-Einträge werden nicht automatisch verwendet. Reale 4K-Testaufnahme ergab mangelhafte Proxy-Bildfolge (19 von 90 Originalbildern, Lichtimpulse verpasst); finale Schutzprüfung verweigerte die Zuordnung bei 10 Quellbildern/s und 267 ms Bildlücke. Erfolgreicher kleinerer automatischer Proxy erneut getestet. Framegenaue Offline-Proxy-Erstellung und reale Geräte-/IndexedDB-/Cloud-Tests bleiben offen. Datenbank und Website unverändert.


## V22.4 – Abschluss
Alle 59 Aufgaben fortgeführt. 21 im bisherigen Teiltestumfang erledigt, 38 offen/teilweise; kein neuer Haken ohne ausreichenden Nachweis. Die nächste Masterliste wird erst nach Abschlussprüfung und Archivierung dieser Liste angelegt. Ideen werden bis dahin getrennt gesammelt. Keine Datenbankmigration und keine Website-Veröffentlichung.


## V22.4 – Revision 2: Fortlaufende Masterliste
Auf Nutzerwunsch ersetzt diese Regel das bisherige Modell separater Masterlisten. Die sieben vorgemerkten Ideen sind als Aufgaben 60–66 integriert. Die ursprünglichen 59 Aufgaben bleiben unverändert. Kein Code-, Datenbank- oder Website-Eingriff und keine neue Funktionsprüfung in dieser Listenrevision. Nächster Entwicklungsschritt: V22.5 mit der fortlaufenden 66-Punkte-Grundlage.


## V22.5 – Abschluss
Alle 66 bisherigen Aufgaben einzeln fortgeführt; zwei konkrete neue Ideen als 67–68 integriert. 68 Aufgaben, 21 im bisherigen Teiltestumfang erledigt, 47 offen/teilweise. HEVC-Konfiguration, Zeitindex und fraktionale CFR-Raster, versionierte Proxy-Profile und expliziter Cache-Wechsel implementiert. 36 Index-/Diagnosefälle, 27 Bildratenfälle, 266 dekodierte Proxy-Bilder mit max. 0,5 ms Zeitstempelabweichung, 22 Cache- und 12 Profilfälle, 13 Qualitätsschutzfälle und 12 ausgewählte Regressionstestskripte nach Wiederholung bestanden. Keine echte HEVC-/WebCodecs-Dekodierung, keine vollständige VFR- oder B-Frame-Ausgabe, keine neue Produktivfreigabe. Nächste Grundlage ist diese Liste V22.5. Datenbank und Website unverändert.


## V22.6 – Abschluss
Alle 68 bisherigen Aufgaben einzeln fortgeführt; 69 und 70 unmittelbar integriert. 70 Aufgaben, 21 im bisherigen Teiltestumfang erledigt, 49 offen/teilweise. Keine neue vollständige Freigabe. Unabhängige MP4-Dateidiagnose, strukturelle Robustheit, selektive Cache-Löschung, HEVC-/VFR-Metadaten und Schlüsselbild-Segmentplanung. Zusätzlicher 4K-Lauf wegen Testumgebungs-Zeitlimit nicht abgeschlossen. Keine Datenbankmigration und keine Website-Veröffentlichung. Diese Liste ist die verbindliche Grundlage für V22.7.


## V22.7 – Abschluss
Alle 70 bisherigen Aufgaben einzeln fortgeführt; 71–72 unmittelbar integriert. 72 Aufgaben, 21 im bisherigen Teiltestumfang erledigt, 51 offen/teilweise. Keine neuen Haken. Segmentierter Blob-Mux, Sitzungs-Wiederaufnahme, AVC-SPS-Farbanalyse und Cache-Änderungsmeldungen implementiert. Tonloser 4K-Test erfolgreich; zwei 4K-Tonläufe durch bestehende Qualitätsprüfung abgewiesen. Keine neue Produktionsfreigabe. Datenbank und Website unverändert. Diese Liste ist die verbindliche Grundlage für V22.8.


## V22.8 – Abschluss
Alle 72 bisherigen IDs einzeln fortgeführt; neue Aufgaben 73–74 unmittelbar integriert. 74 Aufgaben, 21 im bisherigen Teiltestumfang erledigt, 53 offen/teilweise. Zwei 4K-Tonläufe bestanden (180/180 Bilder, 10 ms interner Restversatz). Persistenter lokaler Checkpoint, Cursor-Metadatenzugriff, optionaler nativer Opus-Encoder und HEVC-SPS-Farbanalyse implementiert. Persistenz und native Opus-Funktion nur mit Testdouble geprüft. Zwei Sitzungs-Wiederholungen nicht byteidentisch, zweiter unabhängiger Bildvergleich zeigt ein falsches Randbild im ununterbrochenen Lauf; Nr. 73 priorisiert. Keine neue Produktionsfreigabe. Datenbank und Website unverändert. Diese Liste ist die verbindliche Grundlage für V22.9.

## V22.10 – Checkpoint Commit Safety
Alle 74 verfügbaren IDs und historischen Nachweise übernommen. Keine Status-Hochstufung. Die übrigen Aufgaben wurden in dieser Version nicht erneut individuell getestet. Die V22.9-Masterliste konnte nicht gefunden werden; mögliche dort neu hinzugefügte IDs müssen vor weiterer Erweiterung abgeglichen werden. Keine neue ID vergeben, da die Verbesserung Teil von Nr. 71 ist. Vollständige Browsernavigation durch Umgebungsrichtlinie blockiert. Keine Änderung der Cloud, Datenbank oder Website.


## V22.11 – Recovery & Presentation Reliability
Alle 74 IDs und 21 bisherigen Teiltest-Abschlüsse erhalten; 53 offen/teilweise. 35 gezielte Teilprüfungen, 69/69 Syntax. Neue Teilaufgaben innerhalb bestehender IDs 65, 70–74. Kein neuer Haken. Fehlende V22.9-Liste erneut nicht gefunden. Browsernavigation ERR_BLOCKED_BY_ADMINISTRATOR; keine echte IndexedDB-, Mehrtab-, Editor-4K- oder Präsentationsfreigabe. Keine Änderung der Cloud, Website oder Produktionsdaten. Nächste Priorität: echte Geräte-/Browserabnahme mit reproduzierbarem Referenzmaterial.


## V22.12 – Presentation Readiness & Recovery Diagnostics
Alle 74 IDs und 21 bisherigen Teiltest-Abschlüsse erhalten; 53 offen/teilweise. 70/70 Editor-Syntaxprüfungen, 1/1 Demo-Syntaxprüfung, 28 neue gezielte und 35 wiederholte Teilprüfungen; 96/96 externe Demo-Bilder und vier Sekunden dekodierter Opus-Ton. Neue Teilaufgaben in bestehenden IDs, kein neuer Haken. Fehlende separate V22.9-Masterliste weiterhin nicht verfügbar (Stand V22.11; keine erneute Bibliothekssuche in V22.12). Erneuter realer Browserstart mit Navigation zur neuen HTML-Datei durch ERR_BLOCKED_BY_ADMINISTRATOR verhindert. Keine echte IDB-, Mehrtab-, Editor-4K- oder Produktionsfreigabe. Keine Änderung der Datenbank oder Website. Offline-Demo getrennt und klar als Vorschau gekennzeichnet. Nächste Priorität: echte Geräteberichte und Abnahme mit Referenzmaterial, danach gezielte Fehlerbehebung.


## V22.13 – Release Candidate & System Hardening
74 IDs und alle bisherigen Nachweise fortgeführt, keine Statusänderung (21 im bisherigen Teiltestumfang erledigt, 53 offen/teilweise). Startdiagnose mit begrenztem Fehlerjournal und acht Strukturprüfungen, lesende Sicherungsdiagnose, Schutz vor konkurrierenden Archiv-Wiederherstellungen, abgesicherte Demo-Öffnung und kontrollierte Player-Ereignisse. Teilaufgaben: Nr. 5 (Syntax), 7 (Wiederherstellung), 57 (End-to-End-Umgebung), 66 (Freigabematrix), 71 (Wiederherstellung). Keine neuen IDs, da bestehende Aufgaben betroffen. 71/71 Editor- und 1/1 Demo-Syntaxprüfungen, 23 neue und 63 wiederholte Teilprüfungen; 96 Demo-Frames und 4 s Audio unabhängig dekodiert. Beide Browsernavigationen weiterhin durch ERR_BLOCKED_BY_ADMINISTRATOR blockiert; keine neue Live-Geräte-, Cloud-, Frame- oder Audio-Synchronitätsfreigabe. V22.9-Masterliste zuletzt in V22.11 erfolglos gesucht; nicht erneut gesucht. Keine Produktivdatenbank-/Website-Änderung. Nächster Fokus: physische Geräteabnahme mit Prüfprotokoll und realem Testprojekt.

## V22.14 – Guided System Acceptance
74 IDs und bisherige Nachweise erhalten. 21 im bisherigen Teiltestumfang erledigt, 53 offen/teilweise. Keine Status-Hochstufung. 36 neue Teilprüfungen (28 Logik/Quellintegration, 8 DOM-Testdouble), 86 Wiederholungsprüfungen; 72/72 Editor- und 1/1 Demo-Syntax. Eingebettetes Demo-Medium bytegleich zur Referenz: 96 dekodierte Bilder, 192.000 Mono-Samples bei 48 kHz. Getrennte Freigabematrix mit 2 automatischen Teilprüfungen und 8 manuellen Stationen, lokale Vorführansicht, exportierbarer Sitzungsbericht. Browserzugriff weiterhin administrativ blockiert. Keine produktive Änderung. Fehlende V22.9-Liste nicht erneut gesucht. Andere Aufgaben in dieser Version nicht erneut individuell geprüft.

## V22.15 – Übergreifende Freigabe
Keine neuen Abschlussmarkierungen. 21/74 im bisherigen Teiltestumfang abgeschlossen, 53 offen/teilweise. Frühere Nachweise bleiben erhalten. Startdiagnose und Produktionsstatus werden nicht automatisch eingeblendet. Keine produktive Cloud-Änderung; fehlende V22.9-Masterliste nicht erneut gesucht.


## V22.16 – Clean Workspace & Final Polish
74 IDs und alle bisherigen Nachweise fortgeführt, keine Statusänderung (21 bisherige Teiltest-Abschlüsse, 53 offen/teilweise). 73/73 Editor- und 1/1 Demo-Syntaxprüfungen, 20 neue gezielte Teilprüfungen und 137 wiederholte Teilprüfungen. 251 statische IDs erhalten. Startdiagnose und Produktionsstatus bleiben ausgeblendet; Fassungsvergleich unabhängig davon zugänglich. Wartungsbereich, kompakte Schnellaktionen und Menü-Navigation implementiert. Echte Browsernavigation administrativ blockiert; Layout, Bedienung und Produktionsfreigabe offen. Fehlende separate V22.9-Masterliste nicht erneut gesucht. Keine produktive Cloud-/Website-Änderung. Alle nicht gezielt geprüften Aufgaben behalten ihre bisherigen Nachweise.


## V22.17 – Creative Workflow & Visual Consistency
74 IDs und bisherige Nachweise erhalten; 21 im bisherigen Teiltestumfang erledigt, 53 offen/teilweise. Keine neuen Haken. 23 neue und 157 wiederholte Teilprüfungen bestanden; 74/74 Editor- und 1/1 Demo-Syntaxprüfungen. Lokale Dateinamensuche, Timeline-Zentrierung ohne Schnittänderung, beständiger Fassungsvergleich, eindeutige Schnellaktionen und gezielte CSS-Verbesserungen. Alle vorherigen 256 statischen IDs einschließlich Script-/Style-IDs erhalten; sieben neue IDs. Startdiagnose und Produktionsstatus bleiben ausgeblendet. 96 Demo-Bilder und vier Sekunden Ton unabhängig dekodiert. Echte Browsernavigation blockiert; vollständige Geräte-, Export- und Team-Abnahme offen. Keine Cloud-/Website-Änderungen.


## V22.18 – Smart Media & Timeline Experience
74 IDs und alle bisherigen Nachweise fortgeführt, keine Statusänderung (21 bisherige Teiltest-Abschlüsse, 53 offen/teilweise). 74/74 Editor- und 1/1 Demo-Syntaxprüfungen, 24 neue gezielte Teilprüfungen und 180 wiederholte Teilprüfungen. 263 bestehende statische IDs erhalten, 266 insgesamt, keine Duplikate. Kombinierte Medienfilter, Verwendungsanzahl, Navigation zu Hauptspur-Clips, mobile Bereichsumschaltung und Schutz bei fehlenden Originalen implementiert. 3.000 Clipreferenzen im isolierten Test geprüft; keine echte Leistungs- oder Layoutmessung. 96 Demo-Bilder und vier Sekunden Ton unabhängig dekodiert. Startdiagnose und Produktionsstatus bleiben ausgeblendet, Wartungsbereich erhalten. Chromium-Navigation blockiert; Geräte-, Export- und Team-Abnahme offen. Fehlende V22.9-Liste nicht erneut gesucht. Keine Cloud-/Website-Änderung. Alle nicht gezielt geprüften Aufgaben behalten ihre bisherigen Nachweise.


## V22.19 – Smart Timeline & Precision Editing
74 IDs und bisherige Nachweise erhalten; 21 bisherige Teilabschlüsse, 53 offen/teilweise. 32 neue und 204 wiederholte Teilprüfungen, 74/74 Editor- und 1/1 Demo-Syntaxprüfungen. 266 bestehende statische IDs erhalten, 267 insgesamt. Clipgrenze und nächster Clip korrigiert; Auswahl unter Abspielkopf, Clipanfang und letztes Export-Rasterbild ergänzt. 9.000 Positionen in 3.000 synthetischen Clipreferenzen geprüft, 800 Rasterintervalle über fünf Bildraten. Keine tatsächliche FPS-, Export-, Quellbild-, Mobil- oder Gerätefreigabe. Demo-Medien unverändert und 96 Bilder sowie vier Sekunden Ton erneut dekodiert. Browsernavigation weiterhin administrativ blockiert. Startdiagnose/Produktionsstatus ausgeblendet, Wartungsbereich erhalten. Keine Cloud-/Website-Änderung. Fehlende V22.9-Masterliste nicht erneut gesucht. Alle nicht gezielt geprüften Aufgaben behalten ihre bisherigen Nachweise.


## V22.20 – Advanced Editing & Intelligent Workflow
74 IDs und bisherige Nachweise erhalten; 21 bisherige Teilabschlüsse, 53 offen/teilweise. 28 neue und 236 wiederholte Teilprüfungen, 75/75 Editor- und 1/1 Demo-Syntaxprüfungen. Alle 267 bestehenden statischen IDs erhalten; 268 insgesamt. Numerische Quellgrenzen, Tempo-Modus, Vorschau der Projektdauer, deterministische Markerzuordnung bei Teilung, effizientere Markersuche, validierter Bearbeitungsplan und Rücknahme bei synchronem Fehler. Audio-/Overlay-/Textzeiten bewusst absolut; keine automatische Ripple-Verschiebung von Zusatzspuren. Wiederherstellung von Schnittdaten im isolierten Test, kein vollständiger Rollback sämtlicher UI-/Export-/Persistenznebenwirkungen. 96 Demo-Bilder und vier Sekunden Ton erneut dekodiert. Startdiagnose und Produktionsstatus bleiben ausgeblendet, Wartungsbereich erhalten. Chromium-Navigation weiterhin blockiert. Keine Live-Export-, Geräte-, Cloud- oder Produktionsfreigabe, keine Änderungen der Datenbank oder Website. Fehlende V22.9-Liste nicht erneut gesucht; übrige Aufgaben und historische Nachweise unverändert.


## V22.22 – Intelligent Audio & Beat Synchronization
74 IDs und bisherige Nachweise erhalten; 21 bisherige Teilabschlüsse, 53 offen/teilweise. 34 neue und 293 wiederholte Teilprüfungen, 77/77 Editor- und 1/1 Demo-Syntaxprüfungen. Alle 269 bestehenden statischen IDs erhalten; 271 insgesamt. Beat-Raster inkl. Musikoffset und Loop; Beat-Magnet explizit opt-in; sichere Vorschläge mit Tempo-/Quelländerungsabgleich und clipbezogenem Markerschutz. Audio-Fade-Presets für ungesperrte Zusatzclips, gemeinsame Hüllkurvenformel. Beat-Commit und Undo/Redo mit VM-Testdoubles geprüft, keine vollständige Browser-/Exportabnahme. Alle übrigen Aufgaben behalten die historischen Nachweise. Keine Cloud- oder Website-Änderung; Wartungsbereich und ausgeblendete Statusfenster erhalten.

## V22.23 – Advanced Audio Transitions & Rhythm Intelligence
77 Aufgaben: 21 erledigt, 53 teilweise offen, 3 noch offen. +3 neu, 0 neu erledigt, 0 wiedereröffnet. 12 bearbeitet (10 bestehende, 2 neue), 56 verbleibend. 28 neue + 327 wiederholte Teilprüfungen, 78/78 Editor-Syntax, 1/1 Demo-Syntax. Browserblocker weiterhin vorhanden. Keine Cloud- oder Website-Änderung.


## V22.24 – Audio Quality & Synchronization Control
77 IDs erhalten, 21 erledigt / 54 teilweise / 2 offen. 13 bearbeitet, 0 neu, 0 neu erledigt, 0 wiedereröffnet, 56 verbleibend. Nr. 77 hat durch Referenzbewertung nachweisbaren Teilfortschritt; echter Musikkorpus bleibt offen. 79/79 Editor- und 1/1 Demo-Syntax, 33 neue und 355 wiederholte Teilprüfungen (388 insgesamt). 96 Bilder und 192.000 Mono-Samples der Offline-Demo unabhängig dekodiert. Kontrollierte Equal-Power-Option, zusätzliche Mixer-Schutzregeln, Sample-Pegel-/RMS-Diagnostik und −1-dBFS-Sample-Grenze für Offline-Mix. Drei synthetische Beat-Referenzen mit dokumentiertem Half-Time-Fehler; 80 ms Audio-zu-Audio-Verzögerung in drei Opus-Fenstern gemessen. Kein gemessener A/V-Versatz, keine True-Peak/LUFS-/Browser-/Live-Cloud-Freigabe. Ausgeblendete Statusfenster und Wartungsbereich erhalten, keine produktiven Änderungen.


## V22.25 – Intelligent Rhythm Detection & Release Quality
77 IDs unverändert, 21 erledigt / 54 teilweise / 2 offen. 12 bearbeitet, 0 neu, 0 neu erledigt, 0 wiedereröffnet, 56 verbleibend. Half-Time-Fehler für die konkrete synthetische Referenz korrigiert, nicht für alle reale Musik nachgewiesen. 405 Node-Teilprüfungen, 79/79 Editor-Syntax, 1/1 Demo-Syntax. Unabhängige synthetische A/V-Referenz zusätzlich mit 80 ms Versatz an drei Ereignissen und 0 ms Drift. Browserprüfung blockiert. Keine produktive Änderung.


## Neue Master-Aufgabe V22.26

78. [~] Bibliotheksbasierte, fortlaufende Schnittfassungsnamen

   - V22.36: Dateinamen 1000111904 · Schnitt 001.mp4 und 003.mp4 in Ordner test sichtbar; globale Nummerierung, lokale Dateinamen und Mehrgeräte-Konflikte offen.
   - V22.28: Bei belegter lokaler Web-Locks-Sperre eindeutige Zeit/Nonce-Fallbackbenennung statt wartendem Zähler; globale Nummerierung offen.
   - Anforderung aus der handschriftlichen Notiz: Schnittfassungen im richtigen Projekt ablegen, nach Projekt auswählbar machen und den Namen aus der Bibliothek mit fortlaufender Schnittnummer übernehmen. Ordner und Filter sind Teilanforderungen der IDs 42 und 54, nicht separat doppelt gezählt.
   - Umsetzung V22.26: Verknüpfte Cloud-Publikation aus bestätigtem Snapshot, bei einem eindeutig identifizierten Hauptmedium dessen Bibliotheksname (lokal bei eindeutigem Original Dateiname), andernfalls Schnittprojektname; „ · Schnitt NNN“ entsprechend bestätigter Projektrevision; MP4/WebM-Endung. Ordner wird nur bei übereinstimmenden bekannten Quellordnern übernommen. Bestehende Fassungen nicht automatisch umbenannt.
   - Teilnachweis: 25 neue Teilprüfungen inklusive Namens-/Gruppierungskern, tatsächlicher Upload-Code mit Testdouble, Sperren und Containerdiagnostik.
   - Abschlussnachweis: reale Team-Cloud-Veröffentlichung, Filter und Rückkehr mit echten Testkonten; Namensregeln bei mehreren Videos/Projekten, Revisionslücken und gleicher Revision separat klären; bei Bedarf echte per-Video-Publikationssequenz mit atomarem Backend-Zähler. Lokaler Download und ungebundener manueller Upload behalten bisherige Namen.


## V22.27 – Intelligent Project & Version Management
78 IDs unverändert, 21 erledigt / 55 teilweise / 2 noch offen, 57 verbleibend. 10 bearbeitet, 0 neu, 0 neu erledigt, 0 wiedereröffnet. 430 wiederholte und 23 neue gezielte Teilprüfungen bestanden. 80/80 Editor-Syntax und 1/1 Demo-Syntax. Beide Browsernavigationen administrativ blockiert. Eingebettete Demo und separate Datei identisch; 96 Bilder und 192.000 Mono-Samples dekodiert. Unabhängige A/V-Referenz 80 ms an drei Ereignissen, keine Drift im Messumfang. Keine echte Editor-Export-/Cloud-/Gerätefreigabe. Die doppelte serverlesende Prüfung ist kein transaktionaler Schutz über Geräte hinweg; bewusst keine produktive Datenbankänderung. Bei bereits bestätigter Revision wird eine zweite verknüpfte Veröffentlichung abgelehnt, auch bei anderer Kodierung. Unverknüpfte Uploads behalten bisherige Namen und sind nicht dedupliziert. Lokale Zählung gilt pro Quellidentität innerhalb desselben Browser-Speicherbereichs; bei Speicherfehlern Datum/Nonce statt erfundener Revisionsnummer. Keine neuen Haken.


## V22.28 – Final Acceptance & Export Reliability
78 IDs unverändert, 21 erledigt / 55 teilweise / 2 offen. 10 bearbeitet, 0 neu, 0 neu erledigt, 0 wiedereröffnet, 57 verbleibend. 453 wiederholte und 15 neue Node-Teilprüfungen. 80/80 Editor-Syntax und 1/1 Demo-Syntax. Unabhängige MP4-Referenz mit 80 ms Sollversatz an drei Ereignissen akzeptiert, Negativkontrolle mit 160 ms abgelehnt. Keine vollständige Editor-Ausgabe geprüft. Browserblocker erneut bestätigt; keine Live-Cloud- oder Gerätefreigabe. Keine Änderungen an produktiver Datenbank/Website. Der lokale Speichervergleich ist kein atomarer Mehrtab-Commit; bei Kontention kann die lokale Dateinummer eine Zeit/Nonce statt einer Sequenz enthalten. Alle historischen Kriterien bleiben unverändert.


# V1.2 – tatsächliches Prüfprotokoll

- Quelle: Phoenix-Flames-Editor-V1.1-preview.html; SHA256 c5a443272eb14d3693dbb0f82c90b96a6f9579454ac664c1f86b7008c8ad344a
- FreeCut: freecut-main/src/features/keyframes/components/dopesheet-editor/frame-utils.ts; MIT, Original-Lizenz im HTML-Kommentar. Nur clampFrame übernommen und typfrei übersetzt.
- Neue Bildnummernavigation im bestehenden Schnittstudio; Frame-Schritte auf letztes gültiges Timeline-Bild begrenzt.
- Skriptblöcke: 106, davon 105 bytegleich, geändert: [11].
- Node-Syntaxprüfungen: 105/105 bestanden.
- Funktionstests: 66 assertions passed (24/25/30/60 fps, Grenzwerte).
- Keine Browser-, GPU-, Cloud-, Audio-/Video- oder Exporttests. Keine neuen Keyframes, Masken, GPU- oder Exportintegration. Keine produktiven Änderungen.
- Exportcode nicht gezielt verändert; gemeinsame Navigation geändert, Auswirkungen auf Laufzeit nicht geprüft.


# V1.3 – Prüfprotokoll

- Basis SHA256: 8189af700fe4571f4857d6c9eab86b59c75e52c1e38e249459dbf22a88ffcf59
- Quelle: freecut-main/src/features/keyframes/utils/animation-easing.ts; MIT-Lizenz bereits im Originaleditor enthalten. Nur animationWindowFrames typfrei übertragen.
- Neues Clip-Animationsfenster im Schnittstudio; liest vorhandene Timeline und FPS. Keine Keyframe-Speicherung oder Renderingwirkung.
- 82 assertions passed; 106/106 nichtleere Skripte Node-Syntax geprüft.
- Entfernen des neuen Blocks reproduziert V1.2 exakt (Textvergleich). Keine Änderung am bisherigen Export- oder Cloud-Code.
- Keine Browser-, GPU-, 4K-, A/V-, Cloud- oder Mobil-Laufzeitprüfung. Keine produktiven Änderungen.
- Alle übrigen Entwicklungsbereiche offen; keine neuen Master-Haken.


# V1.4 – Testprotokoll

Basis: V1.3 SHA256 4c7f95c064f7c0201ca52308b48f4c139db56974e16de5643fcecd0965f44edd

- Node Syntax: 107/107; Fehler: []
- Unit-Test: 15 passed (Exit 0)
- Skriptblöcke: 107 vorher, 108 nachher; positionsgleich unverändert: 105.
- Eigene Implementierung, keine neue FreeCut-Codeübernahme. Vorhandene Lizenzhinweise bleiben erhalten.
- Zoom-Keyframes als Clip-Eigenschaft pf14Keys, Quellzeit in Sekunden; lineare Interpolation, Vorschau über imageFrame. Projektserialisierung und Import verwenden bestehende Clip-Objekte; JSON-Rundlauf nur im Unit-Test geprüft.
- Exportpfad explizit ausgeschlossen; gemeinsame Renderfunktion geändert, Laufzeitregression nicht geprüft.
- Nicht geprüft: Browser, Mobilgerät, Cloud, GPU, reale Exporte, Undo/Redo und Projektimport in der UI. Keine produktiven Änderungen.
- Offen: Exportanbindung, Masken, weitere Transformationen, GPU, Audio-Sync, vollständige Regression.


# V1.4.1 – Testprotokoll
Basis: tatsächliche V1.4-Preview. Eigener Integrationscode, keine neue Fremdcodeübernahme.
- Node --check: 108/108 nichtleere Skriptblöcke bestanden.
- Node Unit-Tests: 10/10 bestanden (Interpolation, Grenzen, JSON, Canvas-Aufrufsequenz und Alpha).
- Chromium/Playwright: Start möglich, Navigation zu lokaler HTML-Datei durch ERR_BLOCKED_BY_ADMINISTRATOR blockiert. Kein bestandener Browser-Test.
- Rotation und Deckkraft werden im bestehenden imageFrame-Pfad angewendet; Export nur bei explizitem Sitzungsschalter. Auch Cover-Render kann betroffen sein. Encoder unverändert, gemeinsamer Renderpfad geändert; keine Exportfreigabe.
- Keine realen 4K60-, GPU-, AV-Sync-, Cloud-, Mobilgeräte- oder vollständigen Regressionstests. Keine produktiven Änderungen.
- Bestehende Master-Checkliste vollständig als Präfix erhalten; keine Statusaufwertung.

# V1.4.2 – Testprotokoll
- Basis: tatsächliche V1.4.1 HTML.
- X/Y-Position in Prozent der Canvas-Abmessungen, harte kreisförmige Maske, lineare Interpolation, bestehender Clip-Keyframe-Editor erweitert.
- 108/108 nichtleere Skripte: Node-Syntax bestanden.
- 8 assertions passed: Mock-Canvas-Aufrufsequenz, neutrale Transformation, Grenzen, JSON und Einfügen.
- Kein echter Pixel-/Browser-/Videoexporttest; keine GPU-, 4K60-, Cloud-, Audio- oder Mobilfreigabe.
- Export bleibt opt-in; bestehender Encoder nicht geändert. Maske folgt Position, wird vor Rotation angewendet; keine weiche Kante.
- Eigener Integrationscode, keine neue FreeCut-Übernahme. Keine produktiven Änderungen.

Keine neuen Master-Haken.


# V1.4.3 – Testprotokoll
- Basis: tatsächliche V1.4.2. Eigener Integrationscode, kein zusätzlicher FreeCut-Import.
- Animierbare Maskenweichheit, transparente wiederverwendete Zwischenfläche, unveränderter harter Pfad bei 0 %.
- Skia Canvas: tatsächliche extrahierte Editorfunktionen; RGB 252, 127, 0 auf schwarzem Hintergrund; 3/3 Assertions.
- JavaScript-Syntax: 108/108.
- FFmpeg: synthetischer testsrc2, H.264, 3840×2160, 60 FPS, 12 Frames; FFprobe bestätigt. Kein Editor-Export oder objektiver Qualitätsvergleich.
- Browser, GPU, Audio, Cloud, mobile Laufzeit und vollständige Regression offen. Scratch-Canvas und bestehender GPU-Hook nicht gemeinsam validiert. Encoder und Cloud-Code nicht absichtlich verändert; experimenteller Export bleibt opt-in. Keine produktive Änderung.
- Keine neuen Master-Haken.


# Foundation V2.0 – Entwicklungszwischenstand
Baseline SHA256: b710cf09e5ff595857031a0e4003cf0a308d6b2269a2c2022911012998a52c5f

- 111/111 JavaScript-Blöcke Syntaxprüfung bestanden.
- Baseline unverändert (SHA256 erneut geprüft).
- Originalcode unverändert bis zum ergänzten CSS/JS vor dem Body-Ende.
- Neue lokale Projektkarten, Events, flache Ordner, Tags, Favoriten, Verwaltungs-Checkpoints, Suchabfragen, Aktivitätsprotokoll, lokale Zähler und Timeline-Höhenregler.
- Keine echte Schnittstand-Verknüpfung, keine automatische Sicherung, keine Cloud-Synchronisierung, keine Medienreferenzen, keine vollständigen Workshop-Module.
- Browser-, Mobil-, Export- und Integrationstests nicht durchgeführt. Keine Freigabe als finale V2.0.
- Keine produktiven Änderungen.

Alle acht Workspace-Aufgaben bleiben bis zur praktischen Prüfung offen. Phasen 1–20 designbestätigt; 21–100 offen. Keine Master-Aufgabe neu als abgeschlossen markiert.


## V2.0.1
Projektintegrität und Timeline-Höhenregler überarbeitet. Keine Master-Aufgabe neu abgeschlossen; 78 Aufgaben, 14 Erweiterungen und 100 Workshop-Phasen bleiben erhalten. Browserabnahme offen.


# V2.0.2 – Testprotokoll
- Grundlage: tatsächliche V2.0.1, unverändert.
- Node --check: 112/112 Skriptblöcke erfolgreich; 110/112 gegenüber V2.0.1 identisch.
- Chromium headless: 12 Sekunden Timeout, Exit 124, kein DOM; keine Browser-Funktionstests bestanden.
- Änderungen: sitzungsgebundene Projektzuordnung, explizite Metadatenmigration, vorhandener Team-Medien-Retry, Timeline-Höhe/Scroll, Seitenleisten-Scroll, Status-Nullprüfung, Vorschaudarstellung.
- Offen: vollständige Medienwiederherstellung, Migration echter Schnitte (alte Karten enthalten keine), Cloud-Kontext, atomare Projektwechsel, mobile Layoutprüfung, 4K60 Exportregression, vollständige Phasen 1–20. Keine produktiven Änderungen. Keine Master-Aufgabe neu abgeschlossen.


# V2.0.3 – Testprotokoll

Baseline: Phoenix-Flames-Studio-V2.0.2-Unified.html
SHA256: 947a732f67ce84ffb679dc4665120343fa5944dfb80b6485b01483337e21806b

- 112/112 nichtleere Skriptblöcke: Node-Syntaxprüfung bestanden.
- Rückvergleich: Entfernen des neuen Diagnoseblocks ergibt exakt den bisherigen Quelltext. Export-, Cloud- und Laborlogik unverändert.
- Zwei identifizierte Laborknoten werden in einen separaten Dialog verschoben, nicht kopiert.
- Nutzerbefunde V2.0.2: 10 MB simulierte Übertragung; beide Testdoubles 24 KiB bytegenau bestätigt; Bestätigungsverlust und Abgleich für B2 dokumentiert. Keine Live-Cloud-Freigabe.
- Browserlayout, Dialogbedienung und Regressionen nicht praktisch geprüft.
- Weitere Medien-/Event-/Cloud-Integration und acht Workspace-Aufgaben nicht abgeschlossen. Keine produktiven Änderungen.

Keine Master-Aufgabe neu abgeschlossen. Alle bisherigen Anforderungen bleiben bestehen.


# V2.0.4 – Testprotokoll

Baseline: Phoenix-Flames-Studio-V2.0.3-Unified.html; SHA256 4f219de38144661415c68dcf237d54e3ee84659b47914bd0a294a3318120ec44

- JavaScript-Syntax: 112 Skripte bestanden.
- Skriptvergleich: 112/113 unverändert; ausschließlich pfUnifiedJS geändert. Diagnose- und Exportskripte unverändert.
- Originaldatei unverändert.
- Änderungen: Eventzuordnung direkt an echten Schnittprojekten, Medienreferenzliste aus Snapshot, Sortierung, Eventfilter mit Projektanzahl, Team-Cloud-Navigation, responsive Projektkarten, sticky Timeline-Leiste und kompakterer Monitor.
- Keine Browser-Funktionsprüfung durchgeführt; keine Exportregression oder Cloud-Übertragung getestet. Sticky-Verhalten und Monitorgröße nicht praktisch validiert.
- Vorherige Nutzerbefunde: V1.1.3 8/8; V2.0.3 Diagnose 4/4; beide Storage-Testdoubles 24 KiB bytegenau laut Browserlabor.
- Vollständige Integration der 20 Phasen, echte Cloud-Referenzauflösung, alle acht Workspace-Aufgaben weiterhin offen bzw. teilimplementiert. Keine produktiven Änderungen.

Keine Master-Aufgabe neu abgeschlossen.

# V2.0.5 – Event löschen
- Basis: V2.0.4 unverändert.
- Nutzerabnahme V2.0.4: 6/7 bestätigt; Team Cloud offen.
- Event löschen mit Bestätigung; zugehörige lokale Projekte werden entkoppelt, Schnittstände, Medienreferenzen und Checkpoints bleiben erhalten. Aktiver Eventfilter wird zurückgesetzt. Bestehende Persistenz und Konfliktprüfung verwendet. Keine Cloud-Löschung.
- 9/9 Node-Assertions der tatsächlichen Löschfunktion bestanden; Syntax des geänderten Skripts bestanden; genau ein Skript geändert, alle anderen unverändert. Keine Browserprüfung.
- Lokale Speicherung bei file:// kann je nach Browser und Dateipfad getrennt sein. Alte Datei behalten.


# V2.0.6 – Event-Integration
- V2.0.5: 3/3 vom Nutzer bestätigte Lösch-Praxistests.
- Event umbenennen, Duplikatprüfung, Filter Ohne Event, aktive Filterkennzeichnung.
- 9 Node-Assertions der extrahierten Originalfunktionen bestanden. Geänderter Skriptblock: Syntax bestanden.
- 112/113 Skriptblöcke unverändert. Baseline bytegleich.
- Keine Browser-, Cloud- oder Exporttests durchgeführt. Keine produktiven Änderungen.
- Vollständige Studio-Integration und acht Workspace-Aufgaben weiterhin offen.


# V2.0.7 – Unified Media Workflow

Baseline: Phoenix-Flames-Studio-V2.0.6-Unified.html, SHA256 b98b722299077e6c9cd5170cd96990eec0972a99002e9ee0a26ef2ab600e06db. Unverändert.

Medienreferenzen im Dashboard nach Event und Suche, direkte Öffnung vorhandener Schnittprojekte. Identität nach Hash, sonst Cloud-ID, sonst projektspezifische ID; keine Dateikopie. Keine Prüfung der Cloud-Verfügbarkeit.

Tests: 6/6 Node-Assertions der tatsächlichen mediaIndex-Funktion; Syntaxprüfung des geänderten Skripts bestanden. 112/113 Skriptblöcke identisch. Keine Browser-, Cloud- oder Exporttests. Keine produktiven Änderungen.

Offen: tatsächliche Medienwiederherstellung, Erstellung eines Schnitts aus Medien, unabhängige Event-Zuordnung von Medien, vollständige visuelle Integration und acht Workspace-Abnahmen.

Keine Master-Aufgabe neu abgeschlossen. 20 Designphasen, 78 Aufgaben, 14 Vorschläge, 100 Workshop-Phasen und bisherige Praxisbefunde bleiben erhalten.


# V2.0.8 – Direct Media Editing
Basis: V2.0.7, Nutzerabnahme 5/5.
- Neue Schnittprojekt-Erstellung aus gespeicherter Medienreferenz, vorhandener Projektvalidator und Öffnungsworkflow.
- Vorschau nur bei passendem, bereits geladenem Original im aktiven Schnitt; kein Cloud-Abruf.
- Cloud-Navigation für Cloud-Referenzen.
- 9 Node-Assertions an extrahierter directSnapshot-Funktion bestanden; Syntax des geänderten Skripts bestanden.
- 112 von 113 Skriptblöcken unverändert. Keine produktiven Änderungen.
- Nicht geprüft: Browser, tatsächliche Wiederherstellung, Export, Cloud.
- Offen: unabhängige Event-Zuordnung von Medien, vollständige Cloud-Integration, Workspace-Abnahme, 4K60.
- Audio-only-Referenz erzeugt Projekt ohne Hauptspurclip.


## V2.0.8.1 – Dashboard Layout
- Veranstaltungen vor Schnittprojekten.
- Medienreferenzen in standardmäßig geschlossenem details-Reiter, Anzahl aktualisiert beim Filtern.
- Syntaxprüfung des geänderten Skripts bestanden; 112/113 Skriptblöcke unverändert.
- Browserprüfung offen. Keine Cloud- oder Exportänderung.


# V2.0.8.2 – Testprotokoll

Basis: Phoenix-Flames-Studio-V2.0.8.1-Unified.html
SHA256 Basis: ed1c980a3396afa2e668852bb615ca4318c29c63a890ec37e3c5ce4f457091a3
SHA256 Ergebnis: d48fe12f2285ccfef35dd0b5a06b09ae4dc76625c58a779c11ec735c90551809

## Tatsächliche Prüfungen
- Node --check des geänderten Skripts: bestanden.
- Skriptvergleich: 112/113 unverändert; ausschließlich pfUnifiedJS geändert.
- Statische Prüfung: genau eine Projektkarten-ID, ein bestehender Projektspeicherschlüssel, Manager in pf16Media, Dashboard-Aktualisierung aus derselben Datenstruktur: bestanden.
- Keine Browser-, Cloud-, Export- oder Geräteprüfung durchgeführt.

## Änderungen
Projektverwaltung in bestehende Team Cloud verschoben; Dashboard mit lokalen Kennzahlen, letztem Projekt, Events, letzten Projektänderungen und Schnellzugriff. Speicherwerte werden nicht erfunden; Link zur vorhandenen Cloud-Übersicht. Keine Änderung der Cloud- oder Exportskripte. Lokale Daten sind weiterhin abhängig vom Browser-Dateipfad. Keine neue Synchronisierung implementiert.

## Offen
Browser-Abnahme, vollständige Designintegration, unabhängige Event-Medien-Zuordnung, Originalwiederherstellung, acht Workspace-Aufgaben und 4K60-Regression. V2.0.8.1 Layout vom Nutzer bestätigt; V2.0.8 Direct Editing nicht vollständig abgenommen.


# V2.0.8.3 – Minimal Team Cloud

Basis: V2.0.8.2, 7/7 Nutzer-Praxistests bestanden.

- Node --check für geändertes Skript: bestanden.
- Skriptvergleich: 112/113 unverändert.
- Bestehende DOM-Elemente für Medienbibliothek und Upload werden verschoben, nicht kopiert.
- Projektaktionen und Eventverwaltung eingeklappt; Projektkarten mit Detailmenü.
- Eventfilter betrifft lokale Projekte/Referenzen, nicht die Cloud-Originalbibliothek.
- Ordner bleiben in vorhandener Medienbibliothek, kein eigener Ordnerreiter.
- Kein Browser-, Cloud- oder Exporttest durchgeführt. CSS und DOM-Integration praktisch offen.
- Keine produktiven Änderungen.


# V2.0.9 – Testprotokoll
Basis: V2.0.8.3, Nutzerabnahme 7/7. Kumuliert 32/33 ausgewählte Prüfpunkte.

- Node --check: geändertes Skript bestanden.
- 113 Skriptblöcke, 112 unverändert; übriger HTML-Quelltext unverändert.
- 3/3 isolierte Tests der tatsächlichen mediaAvailability-Funktion mit simuliertem matchingSource: verfügbar, fehlt, nicht geprüft.
- Wiederherstellung nutzt vorhandenes pf211RetryMedia; nur bei passender aktiver fehlender Cloud-Referenz angeboten. Kann mehrere fehlende Originale des aktiven Schnitts laden. Keine automatische Übertragung.
- Medienaktionen in bestehendes Details-Menü verschoben.
- Keine Browser-, Live-Cloud-, Export- oder Geräteprüfung. Keine produktiven Änderungen.
- Offen: vollständige Vorschauen, unabhängige Event-Zuordnung, Cloud-Integration und Recovery-Abnahme, Audio, Live-Speicherkennzahlen, Ordner, Workspace, 4K60.


# V2.0.9.1 – Testprotokoll
Basis: tatsächliche V2.0.9.
- 113/113 JavaScript-Syntaxprüfungen bestanden (Node --check). 112/113 Skripte bytegleich.
- 10 Assertions der extrahierten produktiven Funktionen bestanden: stabile Identität, Zuordnung, ungültige Events, fehlende Identität, Eventlöschung ohne Projektverlust.
- Original-Event-Zuordnung lokal in bestehendem Projekt-JSON; Cloud-ID bevorzugt, Hash als Alternative. Cloud-Auswahl nutzt vorhandene pf17CloudRows und pcVideos. Keine neuen Netzwerkaufrufe. Referenzfilter berücksichtigt explizite Zuordnung.
- Kein Browser-, Live-Cloud-, Audio- oder 4K60-Exporttest. Cloud-Originalbibliothek selbst noch nicht nach Event gefiltert; keine Team-Synchronisierung der Zuordnung.
- Offen: vollständige Vorschauen, Recovery-Praxistest, direkte Audio-Timeline, Live-Speicherkennzahlen, Ordner, Workspace, Export.
- Dashboard-Code, Export- und Cloud-Skripte unverändert. Keine produktiven Änderungen.


# V2.0.9.2 – Auswahl und Dashboard-Vorschau
- Basis: tatsächliche V2.0.9.1.
- Auswahlbutton entfernt; vorhandene Kartenauswahl und Vorschauklick nutzen choose(r). Goldene Markierung über aria-current.
- Dashboard nutzt vorhandenes gespeichertes JPEG des letzten Projekts; ehrlicher Platzhalter falls keines gespeichert.
- Zwei geänderte Skriptblöcke mit node --check erfolgreich geprüft; 111/113 unverändert.
- Statische Prüfung: Auswahlbutton entfernt, Skriptanzahl unverändert.
- Browser, Cloud und Export nicht praktisch geprüft. Keine produktiven Änderungen.
- V2.0.9.1: Nutzeroberfläche meldet fünf bestandene Prüfpunkte, sechster offen.


# PHOENIX STUDIO V2.0.9.3 – Media Integration & Reliability
Stand: 26.12.2026 · Entwicklungsstand, keine Produktionsfreigabe.

## Unveränderte Basis
- Tatsächliche V2.0.9.2 aus der gespeicherten Datei, 3238394 Bytes.
- Baseline SHA-256: cde3b2e95aa31318c79fc87ad6204b3069a20c40e9c580c1c7a6fd1b989a2ff6 (vor und nach Arbeit identisch).
- Ergebnis SHA-256: 477dda5e72e7d963e562e4f9c7174ef6d7ad58364de343b81457c45a02591fd8, 3247507 Bytes.
- 113 Skriptblöcke, 108 davon bytegleich; geändert: 21 (bestehender Poster-Cache), 24 (Cloud-Galerie), 35 (nur Mehrspur-Einfüge-UI-API), 44 (Cloud-Wiederherstellung), 111 (bestehende integrierte Verwaltung); null neue Skriptblöcke. Ein vorhandener CSS-Wert angepasst.
- MP4-/WebM-Exportblöcke 56, 65 und weitere gewählte Altengine-Blöcke 4, 5, 82, 104, 105 bytegleich. Keine neue Engine oder neue in den Editor eingebundene Abhängigkeit.
- Keine produktiven Backend-Änderungen, keine neuen Provider, keine Uploads/Löschungen/DB-Migrationen, kein neuer Cloud-Account und keine zusätzlichen kostenpflichtigen Dienste. Bestehende Cloud-Grenzen unverändert; echte Nutzung weiterhin abhängig von Providerkontingent. FFmpeg und Skia Canvas ausschließlich Testwerkzeuge, nicht im HTML verteilt.

## Nutzerabnahme der Basis (5/5, von Dennis gemeldet)
1. Video per Anklicken auswählen – bestanden.
2. Goldene Markierung wechselt bei Auswahl anderen Videos – bestanden.
3. Review und Schneiden – bestanden.
4. Dashboard zeigt gespeichertes Projektvorschaubild – bestanden.
5. Weiter bearbeiten – bestanden.

Die bisherige 5/5-Abnahme gilt für V2.0.9.2, nicht automatisch für V2.0.9.3. Historische Praxisbefunde stehen unverändert in der übernommenen Master-Checkliste. Es gibt keine neuen als abgeschlossen erklärten Master-Aufgaben.

## Entwicklungsstand
| Entwicklungsbereich | Ergebnis in V2.0.9.3 | Noch offen |
|---|---|---|
| Eventfilter Originalmedien | Vorhandenes Cloud-Raster nutzt den Eventfilter und vorhandene Ordner; UUID-Dateinamen älterer Cloud-Importe erkannt; explizite lokale Zuordnung vor Cloud-Event, Ordnername und Projektverknüpfung. | Browser-/Live-Cloud-Abnahme; Team-Sync manueller Event-Zuordnung (lokal, kein Schema-Update). |
| Cloud/Projekt | Vorhandene Originalmedium-Aktionen zeigen die verknüpften lokalen Schnitte; Referenz öffnet das zugehörige Original in vorhandener Team Cloud; setzt bei Bedarf Event/Ordner/Cloud-Suche zurück. | Team-weit synchronisierte Event-/Projekt-Verknüpfung; echter Mehrbenutzertest. |
| Wiederherstellung | Lokaler Cache-Hydrate zuerst; gezielter bestehender Cloud-Retry für die ausgewählte Originalreferenz, auch unbenutzte Quellen. Sitzung, aktive Schnittidentität, Größe, Auflösung und Dauer geschützt; gespeicherte SHA-256 zusätzlich geprüft. | Echter Cache- und Cloud-Abruf im Browser; fehlendes Volloriginal bei Cloud-Proxy bleibt manuell zuzuordnen. |
| Medienvorschaubilder | Vorhandener Poster-Cache wiederverwendet; exakt übereinstimmendes geladenes Original liefert Thumbnail, alternativ Pixelerfassung aus schon angeforderter Cloud-Vorschau. Medienreferenzen werden erst bei geöffnetem Reiter aufgebaut. | Cloud-CORS, Geräte und echte Videoelemente in Browser testen; kein zusätzliches automatisches Herunterladen oder Poster-Upload. |
| Direkte Audiobearbeitung | Aus einer vorhandenen Audio-Referenz Ton in den aktiven Videoschnitt auf A3 einfügen, über echte Mehrspur-Engine mit Undo-/Inspector-Anbindung, freier Spurposition und Grenzen. | Browserwiedergabe und Exportmix; nur Audioquellen mit vorhandenem Original im aktiven Schnitt. Reiner Audio-Export nicht unterstützt. |
| Speicherkennzahlen | Im vorhandenen Reiter Speicher & Uploads Anzahl Originale, Reviewdateien und Summe bekannter eindeutiger sichtbarer Bytes; unbekannte Größen separat. | Provider-Gesamtverbrauch und B2-Kontingent ausschließlich über vorhandene autoritative Cloud-Funktionen; kein neuer Live-Quota-Abruf. |
| Ordner/Kontextmenüs | Bestehende Ordnerzählung folgt gefilterten Karten; leere Ordnerauswahl wird aufgelöst. Originalmedium-Aktionen eingeklappt vor den Videos, Verknüpfungen und Event-Zuordnung dort. | Verschachtelte 6-Ebenen-Ordner, gemeinsame Datenänderungen und Browserprüfung. |
| Workspace | Bestehender Timeline-Regler speichert bei Änderung und begrenzt Höhe auf 42 dVH, Programmmonitor behält den bisherigen 36%-Viewport-Ansatz mit dynamischer Mindesthöhe; alte Panelsteuerung bleibt unverändert. Verborgene Medienpane-Vorschauen werden gestoppt. | Alle acht historischen Workspace-Optimierungen bleiben bis zur tatsächlichen visuellen Abnahme offen; Desktop/Mobile und alle vier Panelkombinationen nicht im Browser geprüft. |
| 4K60 Exportregression | Tatsächlicher, byteidentischer Phoenix-MP4-Muxer mit extern erzeugten 4K60-H.264/AAC-Paketen getestet: 60 Bilder, vollständige Dekodierung, identische Frame-Hashes und PCM. | Gesamter Browser-Renderpfad inklusive WebCodecs, Timeline, Effekten, GPU, Schlüsselbildern und A/V-Timing; Präzisions-MP4-Limit der Altengine 2,1 MP weiterhin vorhanden. |

## Master-Anforderungsstand
Die gesamte ursprüngliche Master-Datei ist oben **bytegenau** als Präfix erhalten. Verbindlich bleiben 78 Master-Aufgaben (historischer Stand 21 vollständig im bisherigen Prüfumfang, 55 teilweise, 2 offen), 14 Erweiterungsvorschläge, 8 nicht vollständig praxisabgenommene Workspace-Aufgaben, alle 100 Workshop-Phasen und die 20 designbestätigten Phasen. Keine neue Aufgaben-ID, kein künstlicher Abschluss. Phase 21–100 bleiben offen, vollständige Umsetzung der Phasen 1–20 ist nicht behauptet. Alle bisherigen Lizenzvermerke bleiben erhalten.

Die Tests sind in Phoenix-V2.0.9.3-Testprotokoll.md dokumentiert, ausführbar mit Phoenix-V2.0.9.3-Tests.cjs. 15/15 Testgruppen und 113/113 Syntax; keine Browser-/Live-Cloud-/vollständige Exportabnahme.
