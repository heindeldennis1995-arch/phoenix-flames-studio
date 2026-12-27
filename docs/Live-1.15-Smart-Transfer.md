# Phoenix Flames Studio Live 1.15 – Smart Transfer
Base: `dab88e2cb3794564dda2b0f4c58daa6ecc708d11` (Live 1.14). Release `2.0.10.4-live.15`.

## Changes
- Protected Inbox preview uses the existing owner-authorized `get` endpoint, verifies received byte count and format, and uses one transient blob URL. Closing, refreshing, hiding or invalidating the session removes the preview.
- Optional direct import to the active editor using its existing source validator, fingerprint, local cache and timeline API. Repeat adoption reuses matching content and does not create an additional main-track clip.
- Optional Team Cloud adoption reuses the established upload, capacity reservation, storage and database paths. Documents the confirmation requirement. Existing Cloud supports MP4/WebM; MOV can be locally imported subject to browser support. No automatic transfer to the Cloud.
- Event selection uses the existing local event manager. Assignment and adoption identity are stored in the user's browser; existing hash/cloud event mapping is updated. Event assignment and editor status are local to the current browser and current project, not a new server-side event service.
- Actual available source and matching cloud rows determine status. Same-content repeat imports are deduplicated using SHA-256. Cloud transfer names use the content hash with an existing-name lookup, a browser lock and a unique partial database index. A concurrent unique-key conflict is resolved only after verifying the winner's content.
- Existing guests, share links, upload limitations, consent wording and QR expiry are unchanged. Existing non-transfer manually uploaded cloud originals cannot be compared globally without a full content scan; the cross-device uniqueness guarantee applies to new transfer adoptions with the generated names. No new paid service; existing quotas apply.

## Non-destructive tests
- Browser integration: real headless Chromium and newly generated silent WebM fixtures; owner and cloud endpoints are mocked/intercepted. Auth guard, actual decoding, preview cleanup, truncated file rejection, actual editor import and timeline, local event association, actual local WebM export, duplicate import, optional Cloud confirmation and existing quota/reservation upload engine, proof rejection, duplicate Cloud recognition, simulated cross-device race and session invalidation. No page errors.
- Existing GitHub regression suites: clean-dashboard, dashboard-media, media-cleanup, recovery, timeline, transfer-notification, trash-purge, unified-theme. All passed. 115 nonempty JS blocks syntax checked. Release manifest verified.
- Export script blocks (exportReel and precision renderer) byte-identical to baseline; guest QR generation, upload workflow and legal footer byte-identical.
- Existing Master-Checkliste-original.md unchanged. Its Git blob is `930c246273fecba61450afeacc325c39478d59bb`. The 192 historical Master points were preserved, not re-audited individually in this release.
- SQL uniqueness test on a temporary table: duplicate generated source name rejected, ordinary duplicate names and review media allowed; transaction rolled back. Production unique index installed and verified valid. No existing data edited or deleted by the migration.
- Real owner login, live incoming video, and full live Cloud upload not tested with the user's private account. The WebM export smoke test is real and local; MP4/other formats not separately exercised in this release.

## Applied database change
```sql
CREATE UNIQUE INDEX pf15_transfer_adoption_unique_name
ON public.pf_videos (name)
WHERE media_kind = 'source'
AND name ~ '^PF-Transfer-[0-9a-f]{64}[.](mp4|webm|mov)$';
```
Migration `pf15_transfer_adoption_unique_name`, verified unique and valid. This does not change RLS, authentication, existing media or storage permissions. No production Edge Function modification.
