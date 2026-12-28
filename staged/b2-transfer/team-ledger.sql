-- Staging only, after ledger/shared-quota/download-ledger. No media copied to pf_videos/storage.
BEGIN;
CREATE TABLE public.pf_b2_team_v5 (
 clip_id uuid PRIMARY KEY REFERENCES public.pf_b2_upload_v3(id),
 adopted_by uuid NOT NULL,
 adopted_at timestamptz NOT NULL DEFAULT now(),
 title text NOT NULL CHECK(char_length(title) BETWEEN 1 AND 120),
 revoked_at timestamptz
);
ALTER TABLE public.pf_b2_team_v5 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.pf_b2_team_v5 FROM PUBLIC,anon,authenticated;
GRANT SELECT,INSERT,UPDATE ON public.pf_b2_team_v5 TO service_role;
CREATE FUNCTION public.pf_b2_team_adopt_v5(p_actor uuid,p_id uuid,p_confirm boolean) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE u public.pf_b2_upload_v3%ROWTYPE;t public.pf_b2_team_v5%ROWTYPE;
BEGIN
 IF p_confirm IS DISTINCT FROM true OR NOT EXISTS(SELECT 1 FROM public.pf_members WHERE id=p_actor) THEN RAISE EXCEPTION 'member_or_confirmation'; END IF;
 SELECT * INTO STRICT u FROM public.pf_b2_upload_v3 WHERE id=p_id AND complete;
 IF u.proof->'terms'->>'version' IS DISTINCT FROM 'PF-2026-12-26-R1' OR u.proof->'accepted'->'rights' IS DISTINCT FROM 'true'::jsonb OR u.proof->'accepted'->'license' IS DISTINCT FROM 'true'::jsonb OR u.proof->'accepted'->'consent' IS DISTINCT FROM 'true'::jsonb THEN RAISE EXCEPTION 'proof'; END IF;
 INSERT INTO public.pf_b2_team_v5(clip_id,adopted_by,title) VALUES(p_id,p_actor,'Transfer · '||left(p_id::text,8)) ON CONFLICT(clip_id) DO NOTHING;
 SELECT * INTO STRICT t FROM public.pf_b2_team_v5 WHERE clip_id=p_id;
 IF t.revoked_at IS NOT NULL THEN RAISE EXCEPTION 'reference_revoked'; END IF;
 RETURN jsonb_build_object('id',t.clip_id,'title',t.title,'storage','b2','size',u.size);
END $$;
CREATE FUNCTION public.pf_b2_team_list_v5(p_actor uuid) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM public.pf_members WHERE id=p_actor) THEN RAISE EXCEPTION 'not_member'; END IF;
 RETURN coalesce((SELECT jsonb_agg(jsonb_build_object('id',t.clip_id,'title',t.title,'storage','b2','event',u.event_id,'eventName',e.name,'size',u.size,'mime',u.mime,'date',u.created_at,'partHashes',u.shas,'rightsConfirmed',true) ORDER BY t.adopted_at DESC) FROM public.pf_b2_team_v5 t JOIN public.pf_b2_upload_v3 u ON u.id=t.clip_id LEFT JOIN public.pf_transfer_events_v2 e ON e.id=u.event_id WHERE t.revoked_at IS NULL AND u.complete),'[]'::jsonb);
END $$;
CREATE FUNCTION public.pf_b2_team_charge_v5(p_actor uuid,p_id uuid,p_i integer) RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM public.pf_members WHERE id=p_actor) THEN RAISE EXCEPTION 'not_member'; END IF;
 PERFORM 1 FROM public.pf_b2_team_v5 WHERE clip_id=p_id AND revoked_at IS NULL FOR SHARE;
 IF NOT FOUND THEN RAISE EXCEPTION 'not_shared'; END IF;
 RETURN public.pf_b2_charge_v4(p_id,p_i,NULL);
END $$;
CREATE FUNCTION public.pf_b2_team_revoke_v5(p_actor uuid,p_id uuid) RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM public.pf_members WHERE id=p_actor) THEN RAISE EXCEPTION 'not_member'; END IF;
 UPDATE public.pf_b2_team_v5 SET revoked_at=clock_timestamp() WHERE clip_id=p_id AND revoked_at IS NULL;RETURN FOUND;
END $$;
REVOKE ALL ON FUNCTION public.pf_b2_team_adopt_v5(uuid,uuid,boolean),public.pf_b2_team_list_v5(uuid),public.pf_b2_team_charge_v5(uuid,uuid,integer),public.pf_b2_team_revoke_v5(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_b2_team_adopt_v5(uuid,uuid,boolean),public.pf_b2_team_list_v5(uuid),public.pf_b2_team_charge_v5(uuid,uuid,integer),public.pf_b2_team_revoke_v5(uuid,uuid) TO service_role;
COMMIT;
