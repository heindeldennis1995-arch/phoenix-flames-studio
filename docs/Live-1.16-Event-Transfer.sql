-- Additive, service-role-only event registry and globally serialized admission ledger.
CREATE TABLE public.pf_transfer_events_v2 (
 id text PRIMARY KEY CHECK (id ~ '^[0-9a-f]{32}$'),
 name text NOT NULL CHECK (char_length(name) BETWEEN 1 AND 100),
 guest_token text NOT NULL UNIQUE CHECK (guest_token ~ '^[0-9a-f]{64}$'),
 guest_hash text NOT NULL UNIQUE CHECK (guest_hash ~ '^[0-9a-f]{64}$'),
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL CHECK (expires_at > created_at AND expires_at <= created_at + interval '30 days'),
 disabled_at timestamptz
);
CREATE TABLE public.pf_transfer_allocations_v2 (
 event_id text NOT NULL CHECK (event_id='legacy' OR event_id ~ '^[0-9a-f]{32}$'),
 slot text NOT NULL CHECK (slot ~ '^(10|[1-9])$'),
 signature text NOT NULL CHECK (signature ~ '^[0-9a-f]{64}$'),
 size integer NOT NULL CHECK (size BETWEEN 16 AND 45000000),
 entry jsonb NOT NULL,
 PRIMARY KEY(event_id,slot),
 UNIQUE(event_id,signature)
);
ALTER TABLE public.pf_transfer_events_v2 ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pf_transfer_allocations_v2 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.pf_transfer_events_v2,public.pf_transfer_allocations_v2 FROM PUBLIC,anon,authenticated;
GRANT SELECT,INSERT,UPDATE ON public.pf_transfer_events_v2 TO service_role;
GRANT SELECT,INSERT ON public.pf_transfer_allocations_v2 TO service_role;
CREATE FUNCTION public.pf_transfer_event_create_v2(p_id text,p_name text,p_token text,p_hash text,p_days integer)
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
DECLARE e public.pf_transfer_events_v2%ROWTYPE;
BEGIN
 PERFORM pg_advisory_xact_lock(781624160);
 IF p_days NOT BETWEEN 1 AND 30 OR p_name IS NULL OR char_length(btrim(p_name)) NOT BETWEEN 1 AND 100 OR p_name ~ '[[:cntrl:]]' THEN RAISE EXCEPTION 'invalid event'; END IF;
 IF (SELECT count(*) FROM public.pf_transfer_events_v2)>=100 THEN RAISE EXCEPTION 'event limit'; END IF;
 INSERT INTO public.pf_transfer_events_v2(id,name,guest_token,guest_hash,created_at,expires_at)
 VALUES(p_id,btrim(p_name),p_token,p_hash,now(),now()+make_interval(days=>p_days)) RETURNING * INTO e;
 RETURN jsonb_build_object('id',e.id,'name',e.name,'createdAt',e.created_at,'end',e.expires_at,'disabled',false);
END $$;
CREATE FUNCTION public.pf_transfer_reserve_v2(p_event text,p_signature text,p_size integer,p_candidate jsonb,p_legacy jsonb)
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
 IF occupied>=10 OR used+p_size>150000000 THEN RETURN NULL; END IF;
 SELECT n::text INTO free_slot FROM generate_series(1,10) n WHERE
 NOT EXISTS(SELECT 1 FROM public.pf_transfer_allocations_v2 a WHERE a.event_id=p_event AND a.slot=n::text)
 AND (p_event<>'legacy' OR NOT EXISTS(SELECT 1 FROM jsonb_array_elements(p_legacy) x WHERE x->>'id'=n::text))
 ORDER BY n::integer LIMIT 1;
 IF free_slot IS NULL THEN RETURN NULL; END IF;
 result:=p_candidate||jsonb_build_object('id',free_slot,'size',p_size,'key',p_signature);
 INSERT INTO public.pf_transfer_allocations_v2(event_id,slot,signature,size,entry) VALUES(p_event,free_slot,p_signature,p_size,result);
 RETURN result;
END $$;
REVOKE ALL ON FUNCTION public.pf_transfer_event_create_v2(text,text,text,text,integer),public.pf_transfer_reserve_v2(text,text,integer,jsonb,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_transfer_event_create_v2(text,text,text,text,integer),public.pf_transfer_reserve_v2(text,text,integer,jsonb,jsonb) TO service_role;
CREATE FUNCTION public.pf_transfer_event_stop_v2(p_id text)
RETURNS boolean LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(781624161);
 UPDATE public.pf_transfer_events_v2 SET disabled_at=coalesce(disabled_at,clock_timestamp()) WHERE id=p_id;
 RETURN FOUND;
END $$;
REVOKE ALL ON FUNCTION public.pf_transfer_event_stop_v2(text) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.pf_transfer_event_stop_v2(text) TO service_role;
