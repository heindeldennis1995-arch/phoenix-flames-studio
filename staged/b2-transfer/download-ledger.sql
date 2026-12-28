-- Apply only after ledger.sql in an isolated staging database; defaults block all egress.
BEGIN;
CREATE TABLE public.pf_b2_egress_v4(singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton), charged_bytes bigint NOT NULL DEFAULT 0 CHECK(charged_bytes>=0), supabase_charged_bytes bigint NOT NULL DEFAULT 0 CHECK(supabase_charged_bytes>=0));
INSERT INTO public.pf_b2_egress_v4 DEFAULT VALUES;
CREATE TABLE public.pf_b2_share_v4(hash text PRIMARY KEY CHECK(hash ~ '^[a-f0-9]{64}$'),clip_id uuid NOT NULL REFERENCES public.pf_b2_upload_v3(id), expires timestamptz NOT NULL DEFAULT now()+interval '1 hour',session_hash text UNIQUE CHECK(session_hash ~ '^[a-f0-9]{64}$'),revoked boolean NOT NULL DEFAULT false);
ALTER TABLE public.pf_b2_egress_v4 ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pf_b2_share_v4 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.pf_b2_egress_v4,public.pf_b2_share_v4 FROM PUBLIC,anon,authenticated;
GRANT SELECT,UPDATE ON public.pf_b2_egress_v4 TO service_role;
GRANT SELECT,INSERT,UPDATE ON public.pf_b2_share_v4 TO service_role;
CREATE FUNCTION public.pf_b2_share_v4(p_id uuid,p_hash text) RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM public.pf_b2_upload_v3 WHERE id=p_id AND complete) OR NOT EXISTS(SELECT 1 FROM public.pf_b2_guard_v3 WHERE singleton AND enabled AND download_verified AND valid_until>clock_timestamp() AND download_window_end>clock_timestamp()) THEN RAISE EXCEPTION 'disabled'; END IF;
 INSERT INTO public.pf_b2_share_v4(hash,clip_id) VALUES(p_hash,p_id);RETURN true;
END $$;
CREATE FUNCTION public.pf_b2_redeem_v4(p_hash text,p_session text) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE c uuid;u public.pf_b2_upload_v3%ROWTYPE;
BEGIN
 IF p_session IS NULL OR p_session !~ '^[a-f0-9]{64}$' THEN RAISE EXCEPTION 'invalid_session'; END IF;
 UPDATE public.pf_b2_share_v4 SET session_hash=p_session WHERE hash=p_hash AND session_hash IS NULL AND NOT revoked AND expires>clock_timestamp() RETURNING clip_id INTO c;
 IF NOT FOUND THEN RAISE EXCEPTION 'expired_or_used'; END IF;
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=c AND complete;RETURN to_jsonb(u);
END $$;
CREATE FUNCTION public.pf_b2_revoke_v4(p_hash text) RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN UPDATE public.pf_b2_share_v4 SET revoked=true WHERE hash=p_hash;RETURN FOUND;END $$;
CREATE FUNCTION public.pf_b2_charge_v4(p_id uuid,p_i integer,p_session text) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE g public.pf_b2_guard_v3%ROWTYPE;u public.pf_b2_upload_v3%ROWTYPE;used bigint;edge_used bigint;n bigint;
BEGIN
 PERFORM pg_advisory_xact_lock(781624164);
 SELECT * INTO STRICT g FROM public.pf_b2_guard_v3 WHERE singleton;
 IF NOT g.enabled OR NOT g.account_verified OR NOT g.caps_verified OR NOT g.exclusive_writer OR NOT g.download_verified OR g.valid_until IS NULL OR g.valid_until<=clock_timestamp() OR g.download_window_end IS NULL OR g.download_window_end<=clock_timestamp() THEN RAISE EXCEPTION 'download_disabled'; END IF;
 IF p_session IS NOT NULL AND NOT EXISTS(SELECT 1 FROM public.pf_b2_share_v4 WHERE session_hash=p_session AND clip_id=p_id AND NOT revoked AND expires>clock_timestamp()) THEN RAISE EXCEPTION 'invalid_session'; END IF;
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=p_id AND complete;
 IF p_i IS NULL OR p_i<0 OR p_i>=jsonb_array_length(u.shas) OR jsonb_array_length(u.shas)<>greatest(2,ceil(u.size::numeric/10000000)) THEN RAISE EXCEPTION 'invalid_range'; END IF;
 n:=CASE WHEN u.size<=10000000 THEN CASE WHEN p_i=0 THEN 5000000 ELSE u.size-5000000 END ELSE least(10000000,u.size-p_i::bigint*10000000) END;
 SELECT charged_bytes,supabase_charged_bytes INTO STRICT used,edge_used FROM public.pf_b2_egress_v4 WHERE singleton FOR UPDATE;
 IF n<=0 OR used+n>g.download_budget_bytes OR edge_used+n>g.supabase_budget_bytes THEN RAISE EXCEPTION 'download_budget'; END IF;
 UPDATE public.pf_b2_egress_v4 SET charged_bytes=charged_bytes+n,supabase_charged_bytes=supabase_charged_bytes+n WHERE singleton;
 RETURN to_jsonb(u)||jsonb_build_object('accountId',g.account_id);
END $$;
REVOKE ALL ON FUNCTION public.pf_b2_share_v4(uuid,text),public.pf_b2_redeem_v4(text,text),public.pf_b2_revoke_v4(text),public.pf_b2_charge_v4(uuid,integer,text) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_b2_share_v4(uuid,text),public.pf_b2_redeem_v4(text,text),public.pf_b2_revoke_v4(text),public.pf_b2_charge_v4(uuid,integer,text) TO service_role;
-- A B2 upload must not be offered before the protected download channel has been verified.
CREATE OR REPLACE FUNCTION public.pf_b2_status_v3() RETURNS jsonb LANGUAGE sql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
 SELECT jsonb_build_object('enabled',g.enabled AND g.account_verified AND g.caps_verified AND g.exclusive_writer AND g.valid_until>clock_timestamp() AND g.download_verified AND g.download_window_end>clock_timestamp() AND g.download_budget_bytes>0 AND g.supabase_budget_bytes>0,'accountId',g.account_id,'remaining',greatest(0,9000000000-g.baseline_bytes-coalesce((SELECT sum(size) FROM public.pf_b2_upload_v3),0)),'left',greatest(0,10-(SELECT count(*) FROM public.pf_b2_upload_v3))) FROM public.pf_b2_guard_v3 g WHERE singleton;
$$;
CREATE FUNCTION public.pf_b2_charge_upload_v4(p_id uuid,p_i integer,p_lock uuid) RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE g public.pf_b2_guard_v3%ROWTYPE;u public.pf_b2_upload_v3%ROWTYPE;used bigint;n bigint;
BEGIN
 PERFORM pg_advisory_xact_lock(781624164);
 SELECT * INTO STRICT g FROM public.pf_b2_guard_v3 WHERE singleton;
 IF NOT g.enabled OR NOT g.account_verified OR NOT g.caps_verified OR NOT g.exclusive_writer OR NOT g.download_verified OR g.valid_until IS NULL OR g.valid_until<=clock_timestamp() OR g.download_window_end IS NULL OR g.download_window_end<=clock_timestamp() THEN RAISE EXCEPTION 'disabled'; END IF;
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=p_id AND lock_id=p_lock AND NOT complete;
 IF p_i IS NULL OR p_i<0 OR p_i<>jsonb_array_length(u.shas) OR p_i>=greatest(2,ceil(u.size::numeric/10000000)) THEN RAISE EXCEPTION 'invalid_part'; END IF;
 n:=CASE WHEN u.size<=10000000 THEN CASE WHEN p_i=0 THEN 5000000 ELSE u.size-5000000 END ELSE least(10000000,u.size-p_i::bigint*10000000) END;
 SELECT supabase_charged_bytes INTO STRICT used FROM public.pf_b2_egress_v4 WHERE singleton FOR UPDATE;
 IF n<=0 OR used+n>g.supabase_budget_bytes THEN RAISE EXCEPTION 'edge_budget'; END IF;
 UPDATE public.pf_b2_egress_v4 SET supabase_charged_bytes=supabase_charged_bytes+n WHERE singleton;RETURN true;
END $$;
REVOKE ALL ON FUNCTION public.pf_b2_charge_upload_v4(uuid,integer,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_b2_charge_upload_v4(uuid,integer,uuid) TO service_role;
COMMIT;
