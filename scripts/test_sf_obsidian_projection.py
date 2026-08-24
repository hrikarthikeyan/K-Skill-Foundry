import importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parent
spec=importlib.util.spec_from_file_location("b",ROOT/"sf_obsidian_projection.py"); b=importlib.util.module_from_spec(spec); assert spec.loader; spec.loader.exec_module(b)
PID="sfp-11111111-1111-4111-8111-111111111111"; PID2="sfp-22222222-2222-4222-8222-222222222222"
def proj(root,pid=PID):
 for x in ("Inbox","Context/context-intake/approved","Context/work-intelligence/approved",".skillfoundry"): (root/x).mkdir(parents=True,exist_ok=True)
 (root/".skillfoundry/project.json").write_text(json.dumps({"schema_version":1,"project_id":pid,"created_at":"2026-08-23T00:00:00Z","project_slug_at_creation":root.name}))
 env={"schema_version":1,"project_id":pid,"source_type":"email","source_system":"synthetic","source_id":"s1","occurred_at":"2026-08-23T00:00:00Z","captured_at":"2026-08-23T00:01:00Z","captured_by":"test","title":"T","summary":"summary","tags":["instruction-trust:data-only"]}; dg=b._json_digest(env)
 ctx={"record_schema_version":1,"state":"APPROVED_PROJECT_CONTEXT","project_id":pid,"identity_key":f"{pid}|email|s1","envelope_sha256":dg,"envelope":env}; (root/"Context/context-intake/approved/c.json").write_text(json.dumps(ctx))
 item={"item_id":"wi-1","item_type":"action","title":"Same title","description":"desc","work_scope":"customer_project","ownership":{"semantic":"assigned_to_consultant","stated_actor":"x","normalized_actor_identity":"consultant","ownership_basis":"request","evidence_excerpt":"send", "confidence":.9,"review_state":"approved"},"due":None,"due_basis":"none","due_window":None,"due_resolution":None,"confidence":.9,"source_locator":"uri","evidence":[{"excerpt":"send","excerpt_sha256":b._digest(b"send"),"source_locator":"uri"}]}
 revision={"source_revision":"1","source_digest":dg,"previous_digest":None,"supersedes":None,"superseded_by":None,"source_state":"active","requires_reapproval":False}
 digest_input={"source_identity_key":ctx["identity_key"],"source_envelope_sha256":dg,"source_revision":revision,"item":item}
 work={"record_schema_version":2,"state":"APPROVED_WORK_ITEM","staged_at":"2026-08-23T00:02:00Z","project_id":pid,"source_identity_key":ctx["identity_key"],"source_envelope_sha256":dg,"source_revision":revision,"extraction":{"name":"test","model":"test","run_id":"test"},"item_sha256":b.work_intelligence._pending_digest(digest_input,item),"item":item,"approved_at":"2026-08-23T00:03:00Z","approved_by":"human","approval_reason":"test","pending_record":"Inbox/work-intelligence/pending/w.json"}; (root/"Context/work-intelligence/approved/w.json").write_text(json.dumps(work)); return root,ctx,work
def receipt_for(work, *, verdict="PASS"):
 binding={"subject_type":"wp_c_work_item","subject_id":work["item"]["item_id"],"subject_project_id":work["project_id"],"subject_schema_version":work["record_schema_version"],"subject_digest":work["item_sha256"],"authoritative_record_locator":"Context/work-intelligence/approved/w.json"}
 subject=b.assurance_fabric.subject_binding_sha256(binding)
 receipt={"trust_receipt_schema_version":3,"project_id":work["project_id"],"artifact_id":"x","evaluation_subject_sha256":"a"*64,"subject_binding":binding,"subject_binding_sha256":subject,"evaluator_records":[],"evaluated_at":"2026-08-23T00:00:00Z","verdict":verdict,"checks":[],"errors":[],"warnings":[],"limitations":[]}
 receipt["receipt_binding_sha256"]=b.assurance_fabric.receipt_binding_sha256(project_id=work["project_id"],artifact_id="x",evaluation_digest=receipt["evaluation_subject_sha256"],binding_digest=subject,evaluator_records=[])
 return receipt
class T(unittest.TestCase):
 def test_actual_wp_c_shape_and_properties(self):
  with tempfile.TemporaryDirectory() as d:
   r,_,_=proj(Path(d)/"a"); v=Path(d)/"vault"; b.project(r,v); note=next(v.rglob("*wi-1.md")).read_text(); self.assertIn("sf_owner_semantics",note); self.assertIn("sf_revision",note); self.assertIn(PID,note)
 def test_two_projects_do_not_collide(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,_=proj(Path(d)/"a"); c,_,_=proj(Path(d)/"b",PID2); v=Path(d)/"vault"; b.sync_projects([a,c],v); self.assertEqual(len(list(v.rglob("*wi-1.md"))),2)
 def test_vault_inside_project_or_repo_or_symlink_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,_=proj(Path(d)/"a"); outside=Path(d)/"outside"; outside.mkdir(); (Path(d)/"link").symlink_to(a,target_is_directory=True)
   for v in (a/"vault",Path(d)/"link/vault"):
    with self.assertRaises(b.ProjectionError): b.project(a,v)
   repo=Path(d)/"repo"; (repo/".git").mkdir(parents=True); (repo/"skill-foundry-central").mkdir()
   with self.assertRaises(b.ProjectionError): b.project(a,repo/"vault")
 def test_valid_external_vault_and_path_safety(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,_=proj(Path(d)/"a"); v=Path(d)/"onedrive-vault"; self.assertEqual(b.project(a,v)["counts"]["projects"],1)
 def test_manual_generated_edit_conflicts_not_overwrites(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,_=proj(Path(d)/"a"); v=Path(d)/"vault"; b.project(a,v); p=next(v.rglob("*wi-1.md")); p.write_text(p.read_text()+"personal note") ; m=b.project(a,v); self.assertIn(p.relative_to(v).as_posix(),m["conflicts"]); self.assertIn("personal note",p.read_text())
 def test_source_change_updates_unedited_projection_and_idempotence(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,w=proj(Path(d)/"a"); v=Path(d)/"vault"; first=b.project(a,v); second=b.project(a,v); self.assertEqual(first["files"],second["files"]); w["item"]["description"]="changed"; w["item_sha256"]=b.work_intelligence._pending_digest({"source_identity_key":w["source_identity_key"],"source_envelope_sha256":w["source_envelope_sha256"],"source_revision":w["source_revision"],"item":w["item"]},w["item"]); (a/"Context/work-intelligence/approved/w.json").write_text(json.dumps(w)); b.project(a,v); self.assertIn("changed",next(v.rglob("*wi-1.md")).read_text())
 def test_minimizes_summary_and_lifecycle(self):
  with tempfile.TemporaryDirectory() as d:
   a,c,w=proj(Path(d)/"a"); c["envelope"]["summary"]="x"*5000; c["envelope_sha256"]=b._json_digest(c["envelope"]); (a/"Context/context-intake/approved/c.json").write_text(json.dumps(c)); w["source_envelope_sha256"]=c["envelope_sha256"]; w["source_revision"].update({"source_digest":c["envelope_sha256"],"source_state":"superseded","requires_reapproval":True}); w["item_sha256"]=b.work_intelligence._pending_digest({"source_identity_key":w["source_identity_key"],"source_envelope_sha256":w["source_envelope_sha256"],"source_revision":w["source_revision"],"item":w["item"]},w["item"]); (a/"Context/work-intelligence/approved/w.json").write_text(json.dumps(w)); v=Path(d)/"vault"; b.project(a,v); self.assertEqual(len(next(v.rglob("*context-s1.md")).read_text()),len(next(v.rglob("*context-s1.md")).read_text()[:2000])); self.assertTrue(list((v/"05-Needs-Review").glob("*wi-1*.md")))
 def test_receipt_render_and_cross_project_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,w=proj(Path(d)/"a"); r=receipt_for(w,verdict="BLOCK"); p=a/"Context/assurance-receipts/x"/("a"*64); p.mkdir(parents=True); (p/"receipt-x.json").write_text(json.dumps(r)); v=Path(d)/"vault"; b.project(a,v); self.assertIn("assurance_failure",next(v.rglob("*wi-1.md")).read_text()); r["project_id"]=PID2; (p/"receipt-x.json").write_text(json.dumps(r));
   with self.assertRaises(b.ProjectionError): b.project(a,v)
 def test_authoritative_binding_displays_current_pass_only_for_exact_work(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,w=proj(Path(d)/"a"); r=receipt_for(w); p=a/"Context/assurance-receipts/x"/("a"*64); p.mkdir(parents=True); (p/"receipt-x.json").write_text(json.dumps(r)); v=Path(d)/"vault"; b.project(a,v); note=next(v.rglob("*wi-1.md")).read_text(); self.assertIn("current_pass",note); self.assertIn("receipt-x.json",note)
 def test_workbench_never_guesses_binding_and_exposes_stale_or_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,w=proj(Path(d)/"a"); r=receipt_for(w); p=a/"Context/assurance-receipts/x"/("a"*64); p.mkdir(parents=True); (p/"receipt-x.json").write_text(json.dumps(r)); w["item"]["description"]="revised"; w["item_sha256"]=b.work_intelligence._pending_digest({"source_identity_key":w["source_identity_key"],"source_envelope_sha256":w["source_envelope_sha256"],"source_revision":w["source_revision"],"item":w["item"]},w["item"]); (a/"Context/work-intelligence/approved/w.json").write_text(json.dumps(w)); v=Path(d)/"vault"; b.project(a,v); self.assertIn("digest_mismatch",next(v.rglob("*wi-1.md")).read_text()); w["source_revision"]["requires_reapproval"]=True; w["item_sha256"]=b.work_intelligence._pending_digest({"source_identity_key":w["source_identity_key"],"source_envelope_sha256":w["source_envelope_sha256"],"source_revision":w["source_revision"],"item":w["item"]},w["item"]); (a/"Context/work-intelligence/approved/w.json").write_text(json.dumps(w)); b.project(a,v); self.assertIn("superseded_or_stale",next(v.rglob("*wi-1*.md")).read_text())
 def test_receipt_for_other_item_is_no_receipt_not_inferred(self):
  with tempfile.TemporaryDirectory() as d:
   a,_,w=proj(Path(d)/"a"); r=receipt_for(w); r["subject_binding"]["subject_id"]="wi-other"; r["subject_binding_sha256"]=b.assurance_fabric.subject_binding_sha256(r["subject_binding"]); r["receipt_binding_sha256"]=b.assurance_fabric.receipt_binding_sha256(project_id=PID,artifact_id="x",evaluation_digest=r["evaluation_subject_sha256"],binding_digest=r["subject_binding_sha256"],evaluator_records=[]); p=a/"Context/assurance-receipts/x"/("a"*64); p.mkdir(parents=True); (p/"receipt-x.json").write_text(json.dumps(r)); v=Path(d)/"vault"; b.project(a,v); self.assertIn("no_receipt",next(v.rglob("*wi-1.md")).read_text())
 def test_package(self): b.check_package(ROOT)
if __name__=="__main__": unittest.main()
