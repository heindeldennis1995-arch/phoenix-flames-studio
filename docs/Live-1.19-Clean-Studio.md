# Live 1.19 Clean Studio – Revision 21
Baseline: main commit 95c49e345495f8ce3a2e335bd9eb92dc77d42a43 (Live 1.19 Kompakt).
Scope: editing workspace only. Existing controls, handlers, storage, permissions, other pages and export engine preserved.
- Compact project actions: media import, save/open, project/storage dialog. Actual original controls for local checkpoints, profiles, cache, autosave, versions and feedback restored to their original locations on leaving the studio. Export settings are in the dialog; direct export remains in the project bar.
- Preview tools, motion/diagnostics and quick actions collapsed; timeline navigation in editing-workflow dialog. Actual status warnings remain visible, routine duplicated recovery sentence hidden.
- Consistent theme tokens, panel borders, mobile touch targets, desktop bounded side panels and more space for preview/timeline.
- No new network service, paid dependencies, storage migration or production data changes.
Validation: all eight Node CJS suites and event-transfer edge suite passed; five Chromium suites passed (clean studio at 1440×900 and 393×852, editing workflow including actual local recovery/checkpoints/tracking/conflict, smart media, smart transfer including actual local WebM export, guest consent). Offline synthetic test clips; no real user upload. Original export script blocks 4/56/65 and Master-Checkliste-original.md byte-identical; 192 individual master checks not independently rerun. Manifest bytes/hash verified.
