"""
Configuración de la aplicación usando Pydantic Settings.
"""

from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración principal de la aplicación."""
    
    # Application
    app_name: str = Field(default="MindLytics MVP", description="Nombre de la aplicación")
    app_env: str = Field(default="development", description="Entorno de la aplicación")
    app_version: str = Field(default="0.1.0", description="Versión de la aplicación")
    debug: bool = Field(default=False, description="Modo debug")
    
    # Security
    secret_key: str = Field(..., description="Clave secreta para JWT")
    jwt_exp_min: int = Field(default=60, description="Expiración JWT en minutos")
    
    # Database
    supabase_url: str = Field(..., description="URL de Supabase")
    supabase_db_uri: str = Field(..., description="URI de conexión a la base de datos")
    
    # Google OAuth & APIs
    google_client_id: str = Field(..., description="Google OAuth Client ID")
    google_client_secret: str = Field(..., description="Google OAuth Client Secret")
    google_redirect_uri: str = Field(..., description="Google OAuth Redirect URI")
    frontend_url: Optional[str] = Field(default=None, description="Frontend base URL for auth redirects")
    
    # CORS
    allowed_origins: str = Field(default="http://localhost:3000", description="Orígenes permitidos para CORS (separados por comas)")
    
    # Logging
    log_level: str = Field(default="INFO", description="Nivel de logging")
    log_sync_errors: bool = Field(default=False, description="Mostrar errores de inserción de sync logs en desarrollo")
    
    # AI Configuration
    ai_provider: str = Field(default="openai", description="Proveedor de IA")
    openai_api_key: str = Field(..., description="API Key de OpenAI")
    ai_cheap_model: str = Field(default="gpt-3.5-turbo", description="Modelo de IA económico")
    ai_premium_model: str = Field(default="gpt-4", description="Modelo de IA premium")
    ai_max_cost_per_user_day_clp: int = Field(
        default=1000, 
        description="Costo máximo por usuario por día en CLP"
    )
    ai_max_cost_per_company_month_clp: int = Field(
        default=50000, 
        description="Costo máximo por empresa por mes en CLP"
    )
    
    # External APIs
    crm_api_url: Optional[str] = Field(default=None, description="URL de la API del CRM")
    crm_api_key: Optional[str] = Field(default=None, description="API Key del CRM")
    
    # Cache
    redis_url: str = Field(default="redis://localhost:6379/0", description="URL de Redis")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, description="Límite de requests por minuto")
    rate_limit_per_hour: int = Field(default=1000, description="Límite de requests por hora")
    
    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, v):
        """Validar que el entorno sea válido."""
        allowed_envs = ["development", "staging", "production"]
        if v not in allowed_envs:
            raise ValueError(f"app_env debe ser uno de: {allowed_envs}")
        return v
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        """Validar que el nivel de log sea válido."""
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_levels:
            raise ValueError(f"log_level debe ser uno de: {allowed_levels}")
        return v.upper()
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Obtener lista de orígenes permitidos."""
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]
    
    @property
    def is_development(self) -> bool:
        """Verificar si estamos en entorno de desarrollo."""
        return self.app_env == "development"
    
    @property
    def is_production(self) -> bool:
        """Verificar si estamos en entorno de producción."""
        return self.app_env == "production"
    
    # Pydantic v2 / pydantic-settings v2
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Instancia global de configuración
settings = Settings()