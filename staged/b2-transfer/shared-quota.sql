-- Staging only; apply after ledger.sql. Original v2 logic plus shared clip count.
BEGIN;
CREATE OR REPLACE FUNCTION public.pf_transfer_reserve_v2(p_event text,p_signature text,p_size integer,p_candidate jsonb,p_legacy jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE existing public.pf_transfer_allocations_v2%ROWTYPE; used bigint; occupied integer; free_slot text; result jsonb;
BEGIN
 PERFORM pg_advisory_xact_lock(781624161);
 IF p_event IS NULL OR p_signature IS NULL OR p_signature !~ '^[0-9a-f]{64}$' OR p_size IS NULL OR p_size NOT BETWEEN 16 AND 45000000 OR jsonb_typeof(p_legacy) IS DISTINCT FROM 'array' OR jsonb_array_length(p_legacy)>10 OR jsonb_typeof(p_candidate) IS DISTINCT FROM 'object' THEN RAISE EXCEPTION 'invalid reservation'; END IF;
 IF p_event<>'legacy' AND NOT EXISTS(SELECT 1 FROM public.pf_transfer_events_v2 WHERE id=p_event AND disabled_at IS NULL AND expires_at>clock_timestamp()) THEN RAISE EXCEPTION 'event closed'; END IF;
 IF EXISTS(SELECT 1 FROM jsonb_array_elements(p_legacy) x WHERE (x->>'id') IS NULL OR (x->>'id') !~ '^(10|[1-9])$' OR (x->>'size') IS NULL OR (x->>'size') !~ '^[0-9]{1,8}$' OR (x->>'size')::integer NOT BETWEEN 16 AND 45000000) THEN RAISE EXCEPTION 'invalid legacy reservation'; END IF;
 IF (SELECT count(DISTINCT x->>'id') FROM jsonb_array_elements(p_legacy) x)<>jsonb_array_length(p_legacy) THEN RAISE EXCEPTION 'duplicate legacy reservation'; END IF;
 IF EXISTS(SELECT 1 FROM public.pf_transfer_allocations_v2 a JOIN jsonb_array_elements(p_legacy) x ON a.event_id='legacy' AND a.slot=x->>'id' WHERE a.size<>(x->>'size')::integer) THEN RAISE EXCEPTION 'legacy mismatch'; END IF;
 SELECT * INTO existing FROM public.pf_transfer_allocations_v2 WHERE event_id=p_event AND signature=p_signature;
 IF FOUND THEN RETURN existing.entry; END IF;
 SELECT coalesce(sum(size),0),count(*) INTO used,occupied FROM (
 SELECT size FROM public.pf_transfer_allocations_v2
 UNION ALL SELECT (x->>'size')::integer FROM jsonb_array_elements(p_legacy) x
 WHERE NOT EXISTS(SELECT 1 FROM public.pf_transfer_allocations_v2 a WHERE a.event_id='legacy' AND a.slot=x->>'id')
 ) t;
 IF occupied+(SELECT count(*) FROM public.pf_b2_upload_v3)>=10 OR used+p_size>150000000 THEN RETURN NULL; END IF;
 SELECT n::text INTO free_slot FROM generate_series(1,10) n WHERE
 NOT EXISTS(SELECT 1 FROM public.pf_transfer_allocations_v2 a WHERE a.event_id=p_event AND a.slot=n::text)
 AND (p_event<>'legacy' OR NOT EXISTS(SELECT 1 FROM jsonb_array_elements(p_legacy) x WHERE x->>'id'=n::text))
 ORDER BY n::integer LIMIT 1;
 IF free_slot IS NULL THEN RETURN NULL; END IF;
 result:=p_candidate||jsonb_build_object('id',free_slot,'size',p_size,'key',p_signature);
 INSERT INTO public.pf_transfer_allocations_v2(event_id,slot,signature,size,entry) VALUES(p_event,free_slot,p_signature,p_size,result);
 RETURN result;
END $$;
COMMIT;
