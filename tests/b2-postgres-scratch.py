"""Generate isolated transaction: all objects live in pg_temp, no real data touched.
Use only a test session; no migration is applied. Role grants retained for team-specific objects to check privileges.
"""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
files=['ledger.sql','shared-quota.sql','download-ledger.sql','team-ledger.sql']
print("BEGIN; CREATE TEMP TABLE pf_transfer_events_v2(id text PRIMARY KEY, disabled_at timestamptz, expires_at timestamptz,name text DEFAULT 'Synthetic event'); CREATE TEMP TABLE pf_members(id uuid PRIMARY KEY,name text); CREATE TEMP TABLE pf_transfer_allocations_v2(event_id text,slot text,signature text,size integer,entry jsonb,PRIMARY KEY(event_id,slot));")
for fn in files:
 s=(root/'staged/b2-transfer'/fn).read_text()
 for line in s.splitlines():
  if line.strip() in ('BEGIN;','COMMIT;') or (fn!='team-ledger.sql' and line.startswith(('REVOKE ','GRANT '))):continue
  # Only top-level BEGIN; / COMMIT; are stripped; PL/pgSQL bodies use BEGIN without semicolon.
  print(line.replace('public.','pg_temp.').replace('pg_catalog,public','pg_catalog,pg_temp').replace('781624161','-987624161').replace('781624164','-987624164'))
print('''
DO $test$
DECLARE r jsonb; id uuid; k uuid := gen_random_uuid(); ok boolean; v text := repeat('a',64); h text := repeat('b',40); p jsonb := '{"terms":{"version":"PF-2026-12-26-R1"},"accepted":{"rights":true,"license":true,"consent":true}}'; actor uuid:=gen_random_uuid(); outsider uuid:=gen_random_uuid(); e text := repeat('f',32); rejected boolean;
BEGIN
 IF (pg_temp.pf_b2_status_v3()->>'enabled')::boolean IS DISTINCT FROM false THEN RAISE EXCEPTION 'TEST default guard'; END IF;
 INSERT INTO pg_temp.pf_transfer_events_v2 VALUES(e,NULL,now()+interval '1 hour');
 UPDATE pg_temp.pf_b2_guard_v3 SET enabled=true,account_verified=true,caps_verified=true,exclusive_writer=true,account_id='test',valid_until=now()+interval '1 hour',baseline_bytes=6999999999,download_verified=true,download_budget_bytes=5000016,supabase_budget_bytes=10000032,download_window_end=now()+interval '1 hour';
 r:=pg_temp.pf_b2_reserve_v3(e,v,5000016,p,'video/mp4','test','[]');id:=(r->>'id')::uuid;
 IF pg_temp.pf_b2_reserve_v3(e,v,5000016,p,'video/mp4','test','[]')->>'id'<>id::text THEN RAISE EXCEPTION 'TEST idempotency'; END IF;
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_reserve_v3(e,repeat('c',64),2000000000,p,'video/mp4','test','[]');EXCEPTION WHEN OTHERS THEN IF SQLERRM='quota' THEN rejected:=true; ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST quota boundary';END IF;
 r:=pg_temp.pf_b2_claim_v3(id,e,v,0,h,k,'test');PERFORM pg_temp.pf_b2_charge_upload_v4(id,0,k);PERFORM pg_temp.pf_b2_save_v3(id,k,'provider-id',false,false);PERFORM pg_temp.pf_b2_save_v3(id,k,'provider-id',true,false);
 k:=gen_random_uuid();PERFORM pg_temp.pf_b2_claim_v3(id,e,v,1,h,k,'test');PERFORM pg_temp.pf_b2_charge_upload_v4(id,1,k);PERFORM pg_temp.pf_b2_save_v3(id,k,'provider-id',true,true);
 PERFORM pg_temp.pf_b2_share_v4(id,repeat('d',64));PERFORM pg_temp.pf_b2_redeem_v4(repeat('d',64),repeat('e',64));
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_redeem_v4(repeat('d',64),repeat('1',64));EXCEPTION WHEN OTHERS THEN IF SQLERRM='expired_or_used' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST one-time';END IF;
 INSERT INTO pg_temp.pf_members VALUES(actor,'Synthetic member');
 IF has_function_privilege('anon','pg_temp.pf_b2_team_list_v5(uuid)','EXECUTE') OR has_function_privilege('authenticated','pg_temp.pf_b2_team_charge_v5(uuid,uuid,integer)','EXECUTE') OR NOT has_function_privilege('service_role','pg_temp.pf_b2_team_list_v5(uuid)','EXECUTE') THEN RAISE EXCEPTION 'TEST team privileges'; END IF;
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_team_list_v5(outsider);EXCEPTION WHEN OTHERS THEN IF SQLERRM='not_member' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST outsider';END IF;
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_team_adopt_v5(actor,id,false);EXCEPTION WHEN OTHERS THEN IF SQLERRM='member_or_confirmation' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST confirmation';END IF;
 PERFORM pg_temp.pf_b2_team_adopt_v5(actor,id,true);PERFORM pg_temp.pf_b2_team_adopt_v5(actor,id,true);
 r:=pg_temp.pf_b2_team_list_v5(actor);IF jsonb_array_length(r)<>1 OR (r->0)?'file_id' OR r->0->>'id'<>id::text THEN RAISE EXCEPTION 'TEST reference metadata';END IF;
 PERFORM pg_temp.pf_b2_team_charge_v5(actor,id,0);PERFORM pg_temp.pf_b2_charge_v4(id,1,repeat('e',64));
 PERFORM pg_temp.pf_b2_team_revoke_v5(actor,id);
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_team_charge_v5(actor,id,0);EXCEPTION WHEN OTHERS THEN IF SQLERRM='not_shared' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST reference revoke';END IF;
 DELETE FROM pg_temp.pf_members m WHERE m.id=actor;
 IF NOT EXISTS(SELECT 1 FROM pg_temp.pf_b2_upload_v3 WHERE pf_b2_upload_v3.id=(r->0->>'id')::uuid AND complete) THEN RAISE EXCEPTION 'TEST original preserved';END IF;
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_charge_v4(id,1,NULL);EXCEPTION WHEN OTHERS THEN IF SQLERRM='download_budget' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST egress boundary';END IF;
 IF (SELECT charged_bytes FROM pg_temp.pf_b2_egress_v4)<>5000016 OR (SELECT supabase_charged_bytes FROM pg_temp.pf_b2_egress_v4)<>10000032 THEN RAISE EXCEPTION 'TEST counters';END IF;
 INSERT INTO pg_temp.pf_transfer_allocations_v2 SELECT e,n::text,repeat('2',63)||n::text,16,'{}'::jsonb FROM generate_series(1,9) n;
 IF pg_temp.pf_transfer_reserve_v2(e,repeat('3',64),16,'{}','[]') IS NOT NULL THEN RAISE EXCEPTION 'TEST shared slots old route'; END IF;
 rejected:=false;BEGIN PERFORM pg_temp.pf_b2_reserve_v3(e,repeat('4',64),5000016,p,'video/mp4','test','[]');EXCEPTION WHEN OTHERS THEN IF SQLERRM='quota' THEN rejected:=true;ELSE RAISE;END IF;END;IF NOT rejected THEN RAISE EXCEPTION 'TEST shared slots b2 route';END IF;

END $test$;
ROLLBACK;
SELECT 'scratch SQL assertions passed and rolled back' AS result;
''')
