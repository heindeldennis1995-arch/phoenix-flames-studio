# Live 1.19 – Revision 22 (staging only)
Date: 28.12.2026. Base: b892578f741716f8888219737c9cb7ccb8899121, identical main and intelligence-build-0.1-baseline heads before editing.

## Navigation-Focus restoration
- Studio monitor bar has independent, accessible Fokus and Cinema controls. Fokus hides only the global symbol navigation (including mobile bottom rail). Timeline, library, editor and export controls retain their existing layouts and handlers. Existing Cinema class/handler retained, original button moved into monitor bar; pressing Escape restores navigation, leaving studio resets focus; collapsed preference preserved.
- No new storage or network calls.

## Guest transfer queue (existing Supabase storage only)
- Mobile-compatible multiple file input, original file slices, sequential queue, per-file acknowledged progress, completed receipts and retry of unfinished files.
- Existing two required confirmations and optional personal consent preserved, explicit batch scope; original consent for started uploads must match. Existing per-file SHA-256/sessionStorage key and confirmed part offset reused. Tab-session local resume after reselecting the original file; no promise of automatic process recovery after browser/tab closure.
- Existing server maximum 45,000,000 bytes per clip and shared 10-clip / 150,000,000-byte budget unchanged. Deployed Edge v8 was read-only inspected and confirms those limits and atomic reservations. UI never overrides quota; backend remains authoritative. No B2 migration or cost expansion, no production data writes. Actual OS gallery behavior still requires Android/iOS device testing.

## Validation
- All nine previous Node/Edge suite invocations (eight .cjs, one edge .mjs) passed; eight additional Node VM cases passed: focus state, exit/collapse, CSS scope, selection/count/size, sequential upload, per-file retry/skip, consent. Total test runner reported 17/17. VM tests use stub DOM and mock endpoints; not browser tests or live uploads.
- Added responsive Chromium test scripts for focus and guest queue. Execution blocked at browser launch: /usr/bin/chromium wrapper exists but /usr/lib/chromium/chromium missing. Existing Clean Studio browser test likewise blocked at launch. Cloud browser inspected current production revision 21 only, not the staged code. No mobile device or live export test.
- All existing index script blocks byte-identical except update manifest revision; new appended focus script only. Existing export blocks 4/56/65, original master checklist and transfer Edge/SQL files byte-identical. release.json index hash and bytes verified. The 192 master points were not individually revalidated.
- No production release. The branch is a development checkpoint. Before release, run the browser suites, verify physical Android/iOS multi-selection and actual export/import, reconcile master checklist. B2 2GB/9GB cost-protected upgrade remains outstanding and must not be enabled without full inventory, atomic quota and actual end-to-end testing.
