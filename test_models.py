#!/usr/bin/env python3
"""
Script de prueba para verificar que los modelos y repositorios se importen correctamente.
Este script no requiere conexión a base de datos, solo verifica la estructura.
"""

import sys
import os

# Agregar el directorio src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_models_import():
    """Prueba que todos los modelos se importen correctamente."""
    print("🔍 Probando importación de modelos...")
    
    try:
        from src.domain.models import (
            Company, User, Project, Task, Comment, 
            AttachmentLink, IntegrationAccount, ChatMessage, 
            AIRun, SyncJobLog
        )
        print("✅ Todos los modelos se importaron correctamente")
        
        # Verificar que los modelos tengan las propiedades esperadas
        models_to_check = [
            (Company, ['id', 'name', 'created_at', 'updated_at']),
            (User, ['id', 'company_id', 'email', 'name', 'role']),
            (Project, ['id', 'company_id', 'name', 'status']),
            (Task, ['id', 'company_id', 'project_id', 'title', 'status', 'priority']),
            (Comment, ['id', 'company_id', 'task_id', 'author_id', 'body']),
            (AttachmentLink, ['id', 'company_id', 'task_id', 'url', 'source']),
            (IntegrationAccount, ['id', 'company_id', 'user_id', 'provider']),
            (ChatMessage, ['id', 'company_id', 'user_id', 'role', 'content']),
            (AIRun, ['id', 'company_id', 'user_id', 'model', 'tokens_in', 'tokens_out']),
            (SyncJobLog, ['id', 'company_id', 'job_type', 'status'])
        ]
        
        for model_class, expected_attrs in models_to_check:
            for attr in expected_attrs:
                if not hasattr(model_class, attr):
                    print(f"❌ {model_class.__name__} no tiene el atributo {attr}")
                    return False
            print(f"✅ {model_class.__name__} tiene todos los atributos esperados")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error importando modelos: {e}")
        return False

def test_repositories_import():
    """Prueba que todos los repositorios se importen correctamente."""
    print("\n🔍 Probando importación de repositorios...")
    
    try:
        from src.domain.repositories import (
            CompanyRepository, UserRepository, ProjectRepository,
            TaskRepository, CommentRepository, AttachmentLinkRepository,
            IntegrationAccountRepository, ChatMessageRepository,
            AIRunRepository, SyncJobLogRepository
        )
        print("✅ Todos los repositorios se importaron correctamente")
        
        # Verificar que los repositorios tengan los métodos básicos
        repositories_to_check = [
            CompanyRepository, UserRepository, ProjectRepository,
            TaskRepository, CommentRepository, AttachmentLinkRepository,
            IntegrationAccountRepository, ChatMessageRepository,
            AIRunRepository, SyncJobLogRepository
        ]
        
        basic_methods = ['create', 'get', 'get_multi', 'update', 'delete']
        
        for repo_class in repositories_to_check:
            for method in basic_methods:
                if not hasattr(repo_class, method):
                    print(f"❌ {repo_class.__name__} no tiene el método {method}")
                    return False
            print(f"✅ {repo_class.__name__} tiene todos los métodos básicos")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error importando repositorios: {e}")
        return False

def test_database_config():
    """Prueba que la configuración de base de datos se importe correctamente."""
    print("\n🔍 Probando configuración de base de datos...")
    
    try:
        from src.core.database import get_db, create_tables, drop_tables
        from src.core.config import settings
        
        print("✅ Configuración de base de datos importada correctamente")
        print(f"✅ Database URI configurado: {settings.supabase_db_uri[:20]}...")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error importando configuración de base de datos: {e}")
        return False

def test_alembic_migration():
    """Verifica que la migración de Alembic esté bien formada."""
    print("\n🔍 Verificando migración de Alembic...")
    
    try:
        # Verificar que el archivo de migración existe
        migration_file = "alembic/versions/3e843b835e46_initial_migration.py"
        if not os.path.exists(migration_file):
            print(f"❌ Archivo de migración no encontrado: {migration_file}")
            return False
        
        # Leer el contenido del archivo
        with open(migration_file, 'r') as f:
            content = f.read()
        
        # Verificar que contiene las tablas esperadas
        expected_tables = [
            'companies', 'users', 'projects', 'tasks', 'comments',
            'attachment_links', 'integration_accounts', 'chat_messages',
            'ai_runs', 'sync_job_logs'
        ]
        
        for table in expected_tables:
            if f"create_table('{table}'" not in content:
                print(f"❌ Tabla {table} no encontrada en la migración")
                return False
        
        print("✅ Migración de Alembic contiene todas las tablas esperadas")
        return True
        
    except Exception as e:
        print(f"❌ Error verificando migración: {e}")
        return False

def main():
    """Ejecuta todas las pruebas."""
    print("🚀 Iniciando pruebas de modelos y repositorios...\n")
    
    tests = [
        test_models_import,
        test_repositories_import,
        test_database_config,
        test_alembic_migration
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "="*50)
    print("📊 RESUMEN DE PRUEBAS:")
    print("="*50)
    
    if all(results):
        print("🎉 ¡Todas las pruebas pasaron exitosamente!")
        print("✅ Los modelos y repositorios están correctamente configurados")
        print("✅ La migración de Alembic está bien formada")
        print("✅ El proyecto está listo para usar")
    else:
        print("❌ Algunas pruebas fallaron")
        print("🔧 Revisa los errores anteriores para corregir los problemas")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)