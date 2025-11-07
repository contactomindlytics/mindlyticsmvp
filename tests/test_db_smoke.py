import json
from typing import Dict, Any

from sqlalchemy import create_engine, text, inspect

from src.core.config import settings


def _sync_db_url(url: str) -> str:
    # Alembic env.py: convertir asyncpg a sync si aplica
    return url.replace("postgresql+asyncpg://", "postgresql://", 1)


def test_db_smoke_and_indexes(tmp_path):
    """
    Inserta 1 registro por tabla (respetando FKs), lista índices y FKs,
    y guarda evidencias en JSON. No imprime secretos.
    """
    db_url = _sync_db_url(settings.supabase_db_uri)
    engine = create_engine(db_url, pool_pre_ping=True)
    inspector = inspect(engine)

    expected_tables = [
        "companies","users","projects","tasks","comments",
        "attachment_links","integration_accounts","chat_messages","ai_runs","sync_job_logs"
    ]

    result: Dict[str, Any] = {"tables":{}, "company_id_not_null":[], "indexes":{}, "fks":{}, "insert":{}, "counts":{}}

    with engine.begin() as conn:
        existing = inspector.get_table_names()
        # Verificar tablas e índices/FKs
        for t in expected_tables:
            assert t in existing, f"Missing table: {t}"
            result["tables"][t] = True
            cols = inspector.get_columns(t)
            ci = next((c for c in cols if c['name']=='company_id'), None)
            if t != 'companies':
                assert ci is not None and ci.get('nullable') is False, f"company_id must be NOT NULL on {t}"
                result["company_id_not_null"].append({
                    "table": t,
                    "exists": True,
                    "nullable": False
                })
            idxs = inspector.get_indexes(t)
            result["indexes"][t] = [i['name'] for i in idxs]
            fks = inspector.get_foreign_keys(t)
            result["fks"][t] = [{
                "constrained_columns": fk.get('constrained_columns'),
                "referred_table": fk.get('referred_table'),
                "referred_columns": fk.get('referred_columns')
            } for fk in fks]

        # Inserciones mínimas respetando FKs
        conn.execute(text("INSERT INTO companies (name) VALUES (:name)"), {"name":"QA Co"})
        comp_id = conn.execute(text("SELECT id FROM companies ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["companies"] = {"id": comp_id}

        conn.execute(text("INSERT INTO users (company_id,email,name,role) VALUES (:cid,:em,:nm,:rl)"),
                     {"cid": comp_id, "em":"qa.user@example.com", "nm":"QA User", "rl":"admin"})
        user_id = conn.execute(text("SELECT id FROM users ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["users"] = {"id": user_id}

        conn.execute(text("INSERT INTO projects (company_id,name,status) VALUES (:cid,:nm,:st)"),
                     {"cid": comp_id, "nm":"QA Project", "st":"active"})
        project_id = conn.execute(text("SELECT id FROM projects ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["projects"] = {"id": project_id}

        conn.execute(text("INSERT INTO tasks (company_id,project_id,title,status,priority) VALUES (:cid,:pid,:ti,:st,:pr)"),
                     {"cid": comp_id, "pid": project_id, "ti":"QA Task", "st":"pending", "pr":"medium"})
        task_id = conn.execute(text("SELECT id FROM tasks ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["tasks"] = {"id": task_id}

        conn.execute(text("INSERT INTO comments (company_id,task_id,author_id,body) VALUES (:cid,:tid,:aid,:bd)"),
                     {"cid": comp_id, "tid": task_id, "aid": user_id, "bd":"QA comment"})
        comment_id = conn.execute(text("SELECT id FROM comments ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["comments"] = {"id": comment_id}

        conn.execute(text("INSERT INTO attachment_links (company_id,task_id,url,source) VALUES (:cid,:tid,:url,:src)"),
                     {"cid": comp_id, "tid": task_id, "url":"https://example.com/file", "src":"qa"})
        att_id = conn.execute(text("SELECT id FROM attachment_links ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["attachment_links"] = {"id": att_id}

        # Nota: scopes en DB actual es TEXT; usamos '[]' como JSON string.
        conn.execute(text("INSERT INTO integration_accounts (company_id,user_id,provider,encrypted_tokens,scopes) VALUES (:cid,:uid,:pr,:tok,:sc)"),
                     {"cid": comp_id, "uid": user_id, "pr":"google", "tok":"enc", "sc":"[]"})
        ia_id = conn.execute(text("SELECT id FROM integration_accounts ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["integration_accounts"] = {"id": ia_id}

        conn.execute(text("INSERT INTO chat_messages (company_id,user_id,role,mode,content) VALUES (:cid,:uid,:ro,:mo,:co)"),
                     {"cid": comp_id, "uid": user_id, "ro":"user", "mo":"standard", "co":"hello"})
        cm_id = conn.execute(text("SELECT id FROM chat_messages ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["chat_messages"] = {"id": cm_id}

        conn.execute(text("INSERT INTO ai_runs (company_id,user_id,model,tokens_in,tokens_out,cost_clp,cached) VALUES (:cid,:uid,:m,:tin,:tou,:c,:ca)"),
                     {"cid": comp_id, "uid": user_id, "m":"gpt-4", "tin":10, "tou":20, "c":0.0, "ca":False})
        ai_id = conn.execute(text("SELECT id FROM ai_runs ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["ai_runs"] = {"id": ai_id}

        conn.execute(text("INSERT INTO sync_job_logs (company_id,job_type,status) VALUES (:cid,:jt,:st)"),
                     {"cid": comp_id, "jt":"qa", "st":"completed"})
        sj_id = conn.execute(text("SELECT id FROM sync_job_logs ORDER BY id DESC LIMIT 1")).scalar_one()
        result["insert"]["sync_job_logs"] = {"id": sj_id}

        # Confirmaciones (SELECT COUNT) en la misma transacción
        for t in expected_tables:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar_one()
            assert cnt >= 1, f"Expected at least 1 row in {t}"
            result["counts"][t] = cnt

    # Guardar evidencias
    evidence_path = tmp_path / "db_smoke_results.json"
    with open(evidence_path, "w") as f:
        json.dump(result, f, indent=2)

    # También escribir en evidencia/ del repo si existe
    try:
        from pathlib import Path
        repo_evidence = Path("evidence")
        repo_evidence.mkdir(parents=True, exist_ok=True)
        with open(repo_evidence / "db_smoke_results.json", "w") as f:
            json.dump(result, f, indent=2)
    except Exception:
        # Evitar fallos por permisos y no exponer secretos
        pass