#!/usr/bin/env python3
"""Experimental one-way projection of approved SkillFoundry records.

WP-B renders authoritative records. It never creates projects, recomputes work
or assurance, or writes back from Obsidian into project/central content.
"""
from __future__ import annotations

import hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from project_identity import ProjectIdentityError, read_project_identity

import sf_assurance as assurance_fabric
import sf_work_intelligence as work_intelligence

GENERATED_BY = "skillfoundry-obsidian-projection"
PROJECTION_VERSION = "0.1.5"
SUMMARY_LIMIT = 1200
EXCERPT_LIMIT = 1200
SYSTEM = Path("99-System/projection-manifest.json")
FOLDERS = ("00-Inbox","01-Today","05-Needs-Review","10-Projects","20-Internal","25-Training","30-Actions","40-Decisions","50-Meetings","60-Knowledge","80-Dashboards","90-Templates","99-System")

class ProjectionError(Exception): pass

def _digest(value: bytes) -> str: return hashlib.sha256(value).hexdigest()
def _json_digest(value: Any) -> str: return _digest((json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=False)+"\n").encode())
def _safe(value: str) -> str: return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")[:120] or "item"
def _load(path: Path) -> dict:
    try: data=json.loads(path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ProjectionError(f"invalid JSON {path}: {exc}") from exc
    if not isinstance(data,dict): raise ProjectionError(f"JSON root must be object: {path}")
    return data
def _inside(child: Path, root: Path, label: str) -> Path:
    resolved=child.expanduser().resolve(); base=root.expanduser().resolve()
    try: resolved.relative_to(base)
    except ValueError as exc: raise ProjectionError(f"{label} resolves outside allowed boundary") from exc
    return resolved
def _is_repo(path: Path) -> bool:
    return any((p/".git").exists() and (p/"skill-foundry-central").exists() for p in (path.resolve(),*path.resolve().parents))
def _project(root: Path) -> tuple[Path,dict]:
    root=root.expanduser().resolve()
    try: identity=read_project_identity(root)
    except ProjectIdentityError as exc: raise ProjectionError(str(exc)) from exc
    if identity is None: raise ProjectionError("authoritative project identity missing")
    for name in ("Inbox","Context"):
        if not (root/name).is_dir(): raise ProjectionError(f"project requires {name}")
        _inside(root/name,root,name)
    return root,identity
def ensure_safe_vault(vault: Path, project_roots: list[Path]) -> Path:
    vault=vault.expanduser().resolve()
    if _is_repo(vault): raise ProjectionError("vault cannot be inside SkillFoundry repository")
    for raw in project_roots:
        root,_=_project(raw)
        try: vault.relative_to(root)
        except ValueError: continue
        raise ProjectionError("vault cannot be inside a customer/project root")
    return vault
def init_vault(vault: Path, project_roots: list[Path]) -> Path:
    vault=ensure_safe_vault(vault,project_roots); vault.mkdir(parents=True,exist_ok=True)
    for folder in FOLDERS: (vault/folder).mkdir(parents=True,exist_ok=True)
    return vault
def _front(meta: dict) -> str:
    return "---\n"+"\n".join(f"{k}: {json.dumps(v,ensure_ascii=False)}" for k,v in meta.items() if v is not None)+"\n---\n"
def _generated_path(vault: Path, folder: str, project_id: str, stable_id: str) -> Path:
    return vault/folder/f"SFGEN-{_safe(project_id)}-{_safe(stable_id)}.md"
def _manifest(vault: Path) -> dict:
    path=vault/SYSTEM
    if not path.exists(): return {"generated_by":GENERATED_BY,"files":{},"conflicts":[]}
    data=_load(path)
    if data.get("generated_by")!=GENERATED_BY or not isinstance(data.get("files"),dict): raise ProjectionError("unrecognized projection manifest")
    return data
def _write(path: Path, content: str, vault: Path, previous: dict, new: dict, conflicts: list[str]) -> None:
    rel=path.relative_to(vault).as_posix(); expected=previous.get("files",{}).get(rel)
    if path.exists():
        actual=_digest(path.read_bytes())
        if expected is None or actual!=expected:
            conflicts.append(rel); return
        if path.read_text(encoding="utf-8")==content:
            new[rel]=actual; return
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(content,encoding="utf-8"); new[rel]=_digest(content.encode())
def _context(root: Path, pid: str) -> list[dict]:
    out=[]
    for path in sorted((root/"Context/context-intake/approved").glob("*.json")):
        raw=_load(path); env=raw.get("envelope")
        if raw.get("state")!="APPROVED_PROJECT_CONTEXT" or not isinstance(env,dict): continue
        if raw.get("project_id")!=pid or env.get("project_id")!=pid or raw.get("envelope_sha256")!=_json_digest(env): raise ProjectionError("cross-project/tampered context")
        out.append(raw)
    return out
def _work(root: Path, pid: str) -> list[dict]:
    records=[]
    for path in sorted((root/"Context/work-intelligence/approved").glob("*.json")):
        raw=_load(path)
        if raw.get("state") not in {"APPROVED_WORK_ITEM","APPROVED_PROJECT_CANDIDATE"}: continue
        item=raw.get("item")
        if raw.get("project_id")!=pid or not isinstance(item,dict): raise ProjectionError("cross-project work record")
        try:
            records.append(work_intelligence.validate_approved_work_record(raw, root))
        except work_intelligence.WorkIntelligenceError as exc:
            raise ProjectionError(f"invalid authoritative WP-C work record: {exc}") from exc
    try:
        return work_intelligence.resolve_approved_work_history(records, root)
    except work_intelligence.WorkIntelligenceError as exc:
        raise ProjectionError(f"cannot resolve authoritative WP-C work history: {exc}") from exc
def _receipts(root: Path, pid: str) -> list[dict]:
    out=[]
    for path in sorted((root/"Context/assurance-receipts").glob("**/receipt-*.json")):
        raw=_load(path)
        if raw.get("project_id")!=pid: raise ProjectionError("cross-project Trust Receipt")
        if raw.get("trust_receipt_schema_version")!=3: continue
        raw["_reference"]=str(path.relative_to(root)); out.append(raw)
    return out
def _assurance(receipts: list[dict], raw: dict, lifecycle: str) -> dict:
    # WP-A owns selection, integrity, project binding and lifecycle validity.
    resolution = assurance_fabric.resolve_receipt_for_work(receipts, raw)
    receipt = resolution.get("receipt")
    state = resolution["state"]
    if lifecycle != "current" and state == "current_pass":
        state = "historically_assured"
    elif lifecycle != "current" and state == "current_conditional":
        state = "historically_conditional"
    return {
        "assurance_state": state,
        "trust_receipt": receipt.get("_reference") if isinstance(receipt, dict) else None,
        "assurance_evaluated_at": receipt.get("evaluated_at") if isinstance(receipt, dict) else None,
    }
def _status(raw: dict) -> str:
    rev=raw["source_revision"]; item=raw["item"]
    if rev.get("source_state") in {"superseded","retracted","deleted","corrected"}: return rev["source_state"]
    if rev.get("requires_reapproval") or item.get("ownership",{}).get("review_state")!="approved": return "needs_review"
    if item.get("item_type")=="possible_new_project_workstream": return "possible_new_project_workstream"
    return str(item.get("status","open_current"))
def _render_work(resolved: dict, project_name: str, receipts: list[dict]) -> tuple[str,str,str]:
    raw=resolved["record"]; lifecycle=resolved["lifecycle"]; item=raw["item"]; own=item["ownership"]; rev=raw["source_revision"]; status=_status(raw) if lifecycle == "current" else lifecycle; assurance=_assurance(receipts,raw,lifecycle)
    meta={"generated_by":GENERATED_BY,"projection_version":PROJECTION_VERSION,"sf_project_id":raw["project_id"],"sf_work_item_id":item["item_id"],"sf_work_record_digest":raw["item_sha256"],"sf_lifecycle_state":lifecycle,"sf_lifecycle_reason":resolved["reason"],"sf_current_record_digest":resolved["current_digest"],"sf_work_type":item["item_type"],"sf_owner_semantics":own.get("semantic"),"sf_normalized_actor":own.get("normalized_actor_identity"),"sf_ownership_basis":own.get("ownership_basis"),"sf_review_state":own.get("review_state"),"sf_due":item.get("due"),"sf_due_basis":item.get("due_basis"),"sf_due_original":(item.get("due_resolution")or{}).get("original_phrase"),"sf_relative_date_provenance":item.get("due_resolution"),"sf_source_uri":item.get("source_locator"),"sf_source_digest":raw.get("source_envelope_sha256"),"sf_revision":rev.get("source_revision"),"sf_supersession_state":rev.get("source_state"),"sf_status":status,**assurance}
    excerpt=(item.get("evidence")or[{}])[0].get("excerpt","")[:EXCERPT_LIMIT]
    body=_front(meta)+f"\n# {item.get('title',item['item_id'])}\n\n{item.get('description','')[:SUMMARY_LIMIT]}\n\n> Evidence: {excerpt}\n"
    needs_review = {"assurance_failure", "no_receipt", "digest_mismatch", "superseded_or_stale", "invalid_binding", "evaluation_binding_mismatch", "invalid_work_record", "invalid_receipt"}
    if lifecycle != "current" or status in {"needs_review","superseded","retracted","possible_new_project_workstream"} or assurance["assurance_state"] in needs_review:
        folder = "05-Needs-Review"
    elif item.get("item_type") == "decision":
        folder = "40-Decisions"
    elif item.get("item_type") == "question":
        folder = "05-Needs-Review"
    elif item.get("item_type") == "fyi_no_action":
        source_type = str(raw.get("source_identity_key", "")).split("|", 2)[1] if str(raw.get("source_identity_key", "")).count("|") >= 2 else ""
        folder = "50-Meetings" if source_type in {"meeting", "call"} else "60-Knowledge"
    else:
        folder = "30-Actions"
    stable=item["item_id"] if lifecycle == "current" else item["item_id"] + "-history-" + raw["item_sha256"][:12]
    return folder,stable,body
def sync_projects(project_roots: list[Path], vault: Path) -> dict:
    if not project_roots: raise ProjectionError("at least one project required")
    vault=init_vault(vault,project_roots); previous=_manifest(vault); new={}; conflicts=[]; seen=set(); counts={"projects":0,"work":0,"contexts":0}
    for given in project_roots:
        root,identity=_project(given); pid=identity["project_id"]
        if pid in seen: raise ProjectionError("duplicate immutable project ID")
        seen.add(pid); counts["projects"]+=1; receipts=_receipts(root,pid)
        for raw in _context(root,pid):
            env=raw["envelope"]; meta={"generated_by":GENERATED_BY,"projection_version":PROJECTION_VERSION,"sf_project_id":pid,"sf_source_id":env.get("source_id"),"sf_source_uri":env.get("source_locator"),"sf_source_digest":raw.get("envelope_sha256")}; content=_front(meta)+f"\n# {env.get('title','Context')}\n\n{str(env.get('summary',''))[:SUMMARY_LIMIT]}\n"; _write(_generated_path(vault,"50-Meetings" if env.get("source_type") in {"meeting","call"} else "10-Projects",pid,"context-"+str(env.get("source_id"))),content,vault,previous,new,conflicts); counts["contexts"]+=1
        for raw in _work(root,pid):
            folder,stable,content=_render_work(raw,root.name,receipts); _write(_generated_path(vault,folder,pid,stable),content,vault,previous,new,conflicts); counts["work"]+=1
    for rel,digest in previous.get("files",{}).items():
        if rel not in new and rel not in conflicts:
            path=vault/rel
            if path.exists() and _digest(path.read_bytes())==digest: path.unlink()
            elif path.exists(): conflicts.append(rel)
    manifest={"schema_version":2,"generated_by":GENERATED_BY,"projection_version":PROJECTION_VERSION,"files":new,"conflicts":sorted(set(conflicts)),"counts":counts,"generated_at":datetime.now(timezone.utc).isoformat()}
    (vault/SYSTEM).write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return manifest
def project(project_root: Path,vault: Path)->dict: return sync_projects([project_root],vault)

def check_package(root: Path) -> None:
    if not (root / "sf_obsidian_projection.py").is_file():
        raise ProjectionError("canonical Obsidian projection runtime is missing")
