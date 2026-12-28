-- Staging migration only. No account is enabled by this migration.
BEGIN;
CREATE TABLE public.pf_b2_guard_v3 (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 enabled boolean NOT NULL DEFAULT false,
 account_verified boolean NOT NULL DEFAULT false,
 caps_verified boolean NOT NULL DEFAULT false,
 exclusive_writer boolean NOT NULL DEFAULT false,
 baseline_bytes bigint NOT NULL DEFAULT 9000000000 CHECK(baseline_bytes BETWEEN 0 AND 9000000000),
 account_id text, valid_until timestamptz,
 download_verified boolean NOT NULL DEFAULT false,
 download_budget_bytes bigint NOT NULL DEFAULT 0 CHECK(download_budget_bytes BETWEEN 0 AND 27000000000),
 download_window_end timestamptz,
 supabase_budget_bytes bigint NOT NULL DEFAULT 0 CHECK(supabase_budget_bytes BETWEEN 0 AND 5000000000),
 CHECK(NOT enabled OR (account_verified AND caps_verified AND exclusive_writer AND account_id IS NOT NULL AND valid_until IS NOT NULL))
);
INSERT INTO public.pf_b2_guard_v3 DEFAULT VALUES;
CREATE TABLE public.pf_b2_upload_v3 (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), event_id text NOT NULL,
 signature text NOT NULL CHECK(signature ~ '^[0-9a-f]{64}$'),
 size bigint NOT NULL CHECK(size BETWEEN 5000001 AND 2000000000),
 proof jsonb NOT NULL, mime text NOT NULL CHECK(mime IN ('video/mp4','video/quicktime','video/webm')),
 file_id text UNIQUE, shas jsonb NOT NULL DEFAULT '[]'::jsonb CHECK(jsonb_typeof(shas)='array'),
 pending_sha text CHECK(pending_sha ~ '^[0-9a-f]{40}$'), lock_id uuid,
 complete boolean NOT NULL DEFAULT false, created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(event_id,signature), CHECK(NOT complete OR file_id IS NOT NULL)
);
ALTER TABLE public.pf_b2_guard_v3 ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pf_b2_upload_v3 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.pf_b2_guard_v3,public.pf_b2_upload_v3 FROM PUBLIC,anon,authenticated;
GRANT SELECT ON public.pf_b2_guard_v3 TO service_role;
GRANT SELECT,INSERT,UPDATE ON public.pf_b2_upload_v3 TO service_role;
CREATE FUNCTION public.pf_b2_status_v3() RETURNS jsonb LANGUAGE sql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
 SELECT jsonb_build_object('enabled',g.enabled AND g.account_verified AND g.caps_verified AND g.exclusive_writer AND g.valid_until>clock_timestamp(), 'accountId',g.account_id,'remaining',greatest(0,9000000000-g.baseline_bytes-coalesce((SELECT sum(size) FROM public.pf_b2_upload_v3),0)), 'left',greatest(0,10-(SELECT count(*) FROM public.pf_b2_upload_v3))) FROM public.pf_b2_guard_v3 g WHERE singleton;
$$;
CREATE FUNCTION public.pf_b2_reserve_v3(p_event text,p_signature text,p_size bigint,p_proof jsonb,p_mime text,p_account text,p_legacy jsonb) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE g public.pf_b2_guard_v3%ROWTYPE; u public.pf_b2_upload_v3%ROWTYPE;
BEGIN
 PERFORM pg_advisory_xact_lock(781624161);
 SELECT * INTO STRICT g FROM public.pf_b2_guard_v3 WHERE singleton;
 IF NOT g.enabled OR NOT g.account_verified OR NOT g.caps_verified OR NOT g.exclusive_writer OR g.valid_until IS NULL OR g.valid_until<=clock_timestamp() OR NOT g.download_verified OR g.download_window_end IS NULL OR g.download_window_end<=clock_timestamp() OR g.download_budget_bytes<=0 OR g.supabase_budget_bytes<=0 OR g.account_id IS DISTINCT FROM p_account THEN RAISE EXCEPTION 'guard_closed'; END IF;
 IF p_event IS NULL OR p_signature IS NULL OR p_signature !~ '^[a-f0-9]{64}$' OR p_size IS NULL OR p_size NOT BETWEEN 5000001 AND 2000000000 OR jsonb_typeof(p_proof) IS DISTINCT FROM 'object' OR p_mime IS NULL OR p_mime NOT IN ('video/mp4','video/quicktime','video/webm') THEN RAISE EXCEPTION 'invalid'; END IF;
 IF NOT EXISTS(SELECT 1 FROM public.pf_transfer_events_v2 WHERE id=p_event AND disabled_at IS NULL AND expires_at>clock_timestamp()) THEN RAISE EXCEPTION 'event_closed'; END IF;
 SELECT * INTO u FROM public.pf_b2_upload_v3 WHERE event_id=p_event AND signature=p_signature;
 IF FOUND THEN IF u.size<>p_size OR u.mime<>p_mime OR u.proof->'accepted' IS DISTINCT FROM p_proof->'accepted' THEN RAISE EXCEPTION 'changed'; END IF; RETURN to_jsonb(u); END IF;
 IF jsonb_typeof(p_legacy) IS DISTINCT FROM 'array' OR jsonb_array_length(p_legacy)>10 OR EXISTS(SELECT 1 FROM jsonb_array_elements(p_legacy) x WHERE (x->>'id') IS NULL OR (x->>'id') !~ '^(10|[1-9])$') THEN RAISE EXCEPTION 'invalid_legacy'; END IF;
 IF (SELECT count(*) FROM public.pf_b2_upload_v3)+(SELECT count(*) FROM public.pf_transfer_allocations_v2)+(SELECT count(*) FROM jsonb_array_elements(p_legacy) x WHERE NOT EXISTS(SELECT 1 FROM public.pf_transfer_allocations_v2 a WHERE a.event_id='legacy' AND a.slot=x->>'id'))>=10 OR g.baseline_bytes+coalesce((SELECT sum(size) FROM public.pf_b2_upload_v3),0)+p_size>9000000000 THEN RAISE EXCEPTION 'quota'; END IF;
 INSERT INTO public.pf_b2_upload_v3(event_id,signature,size,proof,mime) VALUES(p_event,p_signature,p_size,p_proof,p_mime) RETURNING * INTO u;
 RETURN to_jsonb(u);
END $$;
CREATE FUNCTION public.pf_b2_claim_v3(p_id uuid,p_event text,p_signature text,p_i integer,p_sha text,p_lock uuid,p_account text) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE g public.pf_b2_guard_v3%ROWTYPE; u public.pf_b2_upload_v3%ROWTYPE; n integer;
BEGIN
 PERFORM pg_advisory_xact_lock(781624161);
 SELECT * INTO STRICT g FROM public.pf_b2_guard_v3 WHERE singleton;
 IF NOT g.enabled OR NOT g.account_verified OR NOT g.caps_verified OR NOT g.exclusive_writer OR g.valid_until IS NULL OR g.valid_until<=clock_timestamp() OR NOT g.download_verified OR g.download_window_end IS NULL OR g.download_window_end<=clock_timestamp() OR g.download_budget_bytes<=0 OR g.supabase_budget_bytes<=0 OR g.account_id IS DISTINCT FROM p_account THEN RAISE EXCEPTION 'guard_closed'; END IF;
 IF NOT EXISTS(SELECT 1 FROM public.pf_transfer_events_v2 WHERE id=p_event AND disabled_at IS NULL AND expires_at>clock_timestamp()) THEN RAISE EXCEPTION 'event_closed'; END IF;
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=p_id AND event_id=p_event AND signature=p_signature FOR UPDATE;
 n:=jsonb_array_length(u.shas);
 IF p_i IS NULL OR p_i<0 OR p_i>n OR p_i>=greatest(2,ceil(u.size::numeric/10000000)) OR p_sha IS NULL OR p_sha !~ '^[a-f0-9]{40}$' OR p_lock IS NULL THEN RAISE EXCEPTION 'invalid_part'; END IF;
 IF p_i<n THEN IF u.shas->>p_i IS DISTINCT FROM p_sha THEN RAISE EXCEPTION 'changed'; END IF; RETURN to_jsonb(u)||jsonb_build_object('replayed',true); END IF;
 IF u.complete OR u.lock_id IS NOT NULL OR (u.pending_sha IS NOT NULL AND u.pending_sha<>p_sha) THEN RAISE EXCEPTION 'busy_or_changed'; END IF;
 UPDATE public.pf_b2_upload_v3 SET lock_id=p_lock,pending_sha=p_sha WHERE id=p_id RETURNING * INTO u;
 RETURN to_jsonb(u);
END $$;
CREATE FUNCTION public.pf_b2_save_v3(p_id uuid,p_lock uuid,p_file text,p_commit boolean,p_complete boolean) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE u public.pf_b2_upload_v3%ROWTYPE; n integer;
BEGIN
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=p_id AND lock_id=p_lock FOR UPDATE;
 IF p_file IS NULL OR p_file='' OR (u.file_id IS NOT NULL AND u.file_id<>p_file) OR p_commit IS NULL OR p_complete IS NULL OR (p_complete AND NOT p_commit) THEN RAISE EXCEPTION 'invalid_save'; END IF;
 n:=jsonb_array_length(u.shas)+1;
 IF p_commit AND p_complete IS DISTINCT FROM (n=greatest(2,ceil(u.size::numeric/10000000))) THEN RAISE EXCEPTION 'invalid_finish'; END IF;
 UPDATE public.pf_b2_upload_v3 SET file_id=p_file,shas=CASE WHEN p_commit THEN shas||jsonb_build_array(pending_sha) ELSE shas END,pending_sha=CASE WHEN p_commit THEN NULL ELSE pending_sha END,lock_id=CASE WHEN p_commit THEN NULL ELSE lock_id END,complete=p_complete WHERE id=p_id RETURNING * INTO u;
 RETURN to_jsonb(u);
END $$;
-- Only a known file ID allows safe same-part retry. Ambiguous starts stay locked.
CREATE FUNCTION public.pf_b2_retry_v3(p_id uuid,p_lock uuid) RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN UPDATE public.pf_b2_upload_v3 SET lock_id=NULL WHERE id=p_id AND lock_id=p_lock AND file_id IS NOT NULL AND NOT complete; RETURN FOUND; END $$;
REVOKE ALL ON FUNCTION public.pf_b2_status_v3(),public.pf_b2_reserve_v3(text,text,bigint,jsonb,text,text,jsonb),public.pf_b2_claim_v3(uuid,text,text,integer,text,uuid,text),public.pf_b2_save_v3(uuid,uuid,text,boolean,boolean),public.pf_b2_retry_v3(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_b2_status_v3(),public.pf_b2_reserve_v3(text,text,bigint,jsonb,text,text,jsonb),public.pf_b2_claim_v3(uuid,text,text,integer,text,uuid,text),public.pf_b2_save_v3(uuid,uuid,text,boolean,boolean),public.pf_b2_retry_v3(uuid,uuid) TO service_role;
COMMIT;
