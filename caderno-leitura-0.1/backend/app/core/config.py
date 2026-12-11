import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]


def _load_env_file() -> None:
    """Carrega variáveis de ambiente de um arquivo .env se presente na raiz do projeto ou em backend/."""
    import sys
    is_pytest = "pytest" in sys.modules or bool(os.environ.get("PYTEST_CURRENT_TEST"))
    for candidate in (BACKEND_DIR.parent / ".env", BACKEND_DIR / ".env"):
        if candidate.is_file():
            try:
                with candidate.open("r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            k, v = line.split("=", 1)
                            k = k.strip()
                            v = v.strip().strip("'\"")
                            # Testes nunca herdam o HD real nem a segunda cópia de backup (feature 090).
                            if is_pytest and k in ("REQUIRE_AUTH", "LEITORUM_STORAGE_ROOT",
                                                   "LEITORUM_SECONDARY_BACKUP_DIR"):
                                continue
                            if k and k not in os.environ:
                                os.environ[k] = v
            except Exception:
                pass


_load_env_file()

# Identidade canônica do proprietário soberano da versão multiusuário
DEFAULT_OWNER_ID: str = "00000000-0000-0000-0000-000000000001"
DEFAULT_OWNER_USERNAME: str = "proprietario"
DEFAULT_OWNER_DISPLAY_NAME: str = "Proprietário do Caderno"

# Configurações de Sessão e Autenticação (F02)
SESSION_COOKIE_NAME: str = "caderno_session"
SESSION_MAX_AGE_SECONDS: int = 30 * 24 * 3600  # 30 dias de inatividade
SESSION_ACTIVITY_THROTTLE_SECONDS: int = 10 * 60  # 10 minutos entre atualizações de last_activity
PASSWORD_MIN_LENGTH: int = 8


def get_allow_registration() -> bool:
    """Informa se o auto-registro de novos usuários está habilitado no ambiente local."""
    val = os.environ.get("ALLOW_REGISTRATION", "true").strip().lower()
    return val in ("true", "1", "yes", "sim")


def get_google_client_id() -> str | None:
    """Retorna o Client ID configurado para o Google Identity Services (GIS) e OAuth, ou None."""
    val = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    return val if val else None


def get_google_client_secret() -> str | None:
    """Retorna o Client Secret configurado para o fluxo Google OAuth 2.0 Web, ou None."""
    val = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    return val if val else None


def get_google_redirect_uri() -> str:
    """Retorna a URL de redirecionamento para o callback do Google OAuth 2.0."""
    return os.environ.get("GOOGLE_REDIRECT_URI", "http://localhost:8000/api/auth/google/callback").strip()


def is_google_auth_enabled() -> bool:
    """Informa se a autenticação via Google está ativada (depende de GOOGLE_CLIENT_ID configurado)."""
    return get_google_client_id() is not None


# Configurações de Rate Limiting e Proteção de Autenticação (F0.6.10)
DEFAULT_RATE_LIMIT_ATTEMPTS = 5
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 300  # 5 minutos
DEFAULT_LOCKOUT_DURATION_SECONDS = 900   # 15 minutos

# Políticas de Rate Limiting por IP (F0.6.10 - Decisão Q1: A)
DEFAULT_AUTH_MAX_ATTEMPTS_PER_MINUTE = 30
DEFAULT_AUTH_MAX_CONSECUTIVE_FAILURES = 5
DEFAULT_AUTH_FAILURE_LOCKOUT_SECONDS = 60


def get_rate_limit_max_attempts() -> int:
    """Número máximo de tentativas inválidas permitidas na janela de tempo."""
    try:
        return int(os.environ.get("RATE_LIMIT_MAX_ATTEMPTS", str(DEFAULT_RATE_LIMIT_ATTEMPTS)))
    except ValueError:
        return DEFAULT_RATE_LIMIT_ATTEMPTS


def get_rate_limit_window_seconds() -> int:
    """Tamanho da janela deslizante de rate limiting em segundos."""
    try:
        return int(os.environ.get("RATE_LIMIT_WINDOW_SECONDS", str(DEFAULT_RATE_LIMIT_WINDOW_SECONDS)))
    except ValueError:
        return DEFAULT_RATE_LIMIT_WINDOW_SECONDS


def get_lockout_duration_seconds() -> int:
    """Duração do bloqueio de conta após sucessivas falhas de autenticação."""
    try:
        return int(os.environ.get("LOCKOUT_DURATION_SECONDS", str(DEFAULT_LOCKOUT_DURATION_SECONDS)))
    except ValueError:
        return DEFAULT_LOCKOUT_DURATION_SECONDS


def get_auth_max_attempts_per_minute() -> int:
    """Teto global de requisições por minuto por IP em endpoints de autenticação."""
    try:
        return int(os.environ.get("CADERNO_AUTH_MAX_ATTEMPTS_PER_MINUTE", str(DEFAULT_AUTH_MAX_ATTEMPTS_PER_MINUTE)))
    except ValueError:
        return DEFAULT_AUTH_MAX_ATTEMPTS_PER_MINUTE


def get_auth_max_consecutive_failures() -> int:
    """Número máximo de falhas consecutivas de senha antes do bloqueio temporário do IP."""
    try:
        return int(os.environ.get("CADERNO_AUTH_MAX_CONSECUTIVE_FAILURES", str(DEFAULT_AUTH_MAX_CONSECUTIVE_FAILURES)))
    except ValueError:
        return DEFAULT_AUTH_MAX_CONSECUTIVE_FAILURES


def get_auth_failure_lockout_seconds() -> int:
    """Tempo de bloqueio temporário (segundos) ao atingir o limite de falhas consecutivas."""
    try:
        return int(os.environ.get("CADERNO_AUTH_FAILURE_LOCKOUT_SECONDS", str(DEFAULT_AUTH_FAILURE_LOCKOUT_SECONDS)))
    except ValueError:
        return DEFAULT_AUTH_FAILURE_LOCKOUT_SECONDS



def get_session_cookie_secure() -> bool | None:
    """Retorna configuração explícita de Secure para cookies de sessão, ou None para detecção dinâmica."""
    val = os.environ.get("SESSION_COOKIE_SECURE")
    if val is None:
        return None
    return val.strip().lower() in ("true", "1", "yes", "sim")


def is_auth_required() -> bool:
    """Verifica se autenticação é estritamente obrigatória para requisições sem credenciais.

    - Se REQUIRE_AUTH estiver explicitamente definido no ambiente, respeita o valor.
    - Se estiver executando suíte legada com pytest e REQUIRE_AUTH não estiver configurado,
      permite fallback controlado ao proprietário padrão para retrocompatibilidade total.
    - Em ambiente de produção e execução normal, retorna True (autenticação obrigatória).
    """
    import sys

    val = os.environ.get("REQUIRE_AUTH")
    if val is not None:
        return val.strip().lower() in ("true", "1", "yes", "sim")
    if ("pytest" in sys.modules or os.environ.get("PYTEST_CURRENT_TEST")) and not os.environ.get("ENFORCE_AUTH_TESTS"):
        return False
    return True





def get_frontend_dist_path() -> Path:
    """Retorna o caminho do build do frontend independente da pasta atual."""
    return BACKEND_DIR.parent / "frontend" / "dist"


def get_storage_root() -> Path | None:
    """Raiz única de armazenamento (``LEITORUM_STORAGE_ROOT``, feature 090-A), sem criar nada.

    Contém ``db/caderno.db``, ``backups/`` e, legados, ``covers/`` e ``avatars/``. As variáveis
    ``CADERNO_*`` explícitas continuam valendo e vencem a raiz.
    """
    configured = os.environ.get("LEITORUM_STORAGE_ROOT", "").strip()
    if not configured:
        return None
    path = Path(configured).expanduser()
    if not path.is_absolute():
        raise ValueError("LEITORUM_STORAGE_ROOT deve ser um caminho absoluto.")
    return path


def get_root_database_path() -> Path | None:
    """Banco dentro da raiz, quando a raiz está ativa e CADERNO_DATABASE_PATH não a substitui."""
    root = get_storage_root()
    if root is None or os.environ.get("CADERNO_DATABASE_PATH"):
        return None
    return root / "db" / "caderno.db"


def _root_subdir(name: str) -> Path:
    """Subpasta da raiz; só é criada se a raiz existir e tiver o marcador do Leitorum."""
    from app.core.storage import verify_root

    root = get_storage_root()
    assert root is not None
    verify_root(root)
    path = root / name
    path.mkdir(exist_ok=True)
    return path.resolve()


def _uses_root(database_path: Path | None) -> bool:
    root_db = get_root_database_path()
    if root_db is None:
        return False
    if database_path is None:
        return True
    return os.path.normcase(Path(database_path).resolve()) == os.path.normcase(root_db.resolve())


def get_database_path() -> Path:
    """Retorna o caminho absoluto canônico do banco de dados ativo.

    Precedência: CADERNO_DATABASE_PATH (absoluto) > LEITORUM_STORAGE_ROOT/db/caderno.db >
    BACKEND_DIR / 'data' / 'caderno.db'. Nunca cria pastas.
    """
    configured = os.environ.get("CADERNO_DATABASE_PATH")
    if configured:
        path = Path(configured).expanduser()
        if not path.is_absolute():
            raise ValueError("CADERNO_DATABASE_PATH deve ser um caminho absoluto.")
        return path.resolve()
    root_db = get_root_database_path()
    if root_db is not None:
        return root_db
    return BACKEND_DIR / "data" / "caderno.db"


def get_backup_dir(database_path: Path | None = None) -> Path:
    """Retorna o diretório dedicado a snapshots e backups.

    Com a raiz de armazenamento ativa, é ``<raiz>/backups`` (exige o marcador da raiz); senão,
    ``<pasta do banco>/backups``. Garante que o diretório exista.
    """
    if _uses_root(database_path):
        return _root_subdir("backups")
    base_db = database_path or get_database_path()
    backup_dir = base_db.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    return backup_dir.resolve()


def get_vault_dir() -> Path:
    """Cofre de imagens cifradas (feature 090-B): ``<raiz>/vault`` com a raiz ativa; senão, junto do banco."""
    if _uses_root(None):
        return _root_subdir("vault")
    vault = get_database_path().parent / "vault"
    vault.mkdir(parents=True, exist_ok=True)
    return vault.resolve()


def get_secondary_backup_dir() -> Path | None:
    """Segunda cópia dos backups (``LEITORUM_SECONDARY_BACKUP_DIR``), obrigatoriamente fora da raiz."""
    configured = os.environ.get("LEITORUM_SECONDARY_BACKUP_DIR", "").strip()
    if not configured:
        return None
    path = Path(configured).expanduser()
    if not path.is_absolute():
        raise ValueError("LEITORUM_SECONDARY_BACKUP_DIR deve ser um caminho absoluto.")
    root = get_storage_root()
    if root is not None and path.resolve().is_relative_to(root.resolve()):
        raise ValueError("A segunda cópia de backup precisa ficar fora da pasta de armazenamento.")
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def get_covers_dir(database_path: Path | None = None) -> Path:
    """Retorna o diretório dedicado a capas de livros (<db_dir>/covers).

    Se CADERNO_COVERS_DIR estiver configurado no ambiente, valida que seja
    um caminho absoluto (disparando ValueError caso contrário) e o resolve.
    Caso padrão: retorna o diretório 'covers' no mesmo pai do banco de dados ativo.
    Garante que o diretório exista antes de retornar seu caminho canônico resolvido.
    """
    configured = os.environ.get("CADERNO_COVERS_DIR")
    if configured:
        path = Path(configured).expanduser()
        if not path.is_absolute():
            raise ValueError("CADERNO_COVERS_DIR deve ser um caminho absoluto.")
        covers_dir = path.resolve()
    elif _uses_root(database_path):
        return _root_subdir("covers")
    else:
        base_db = database_path or get_database_path()
        covers_dir = (base_db.parent / "covers").resolve()

    covers_dir.mkdir(parents=True, exist_ok=True)
    return covers_dir


def get_avatars_dir(database_path: Path | None = None) -> Path:
    """Retorna o diretório dedicado a avatares de usuários (<db_dir>/avatars).

    Se CADERNO_AVATARS_DIR estiver configurado no ambiente, valida que seja
    um caminho absoluto (disparando ValueError caso contrário) e o resolve.
    Caso padrão: retorna o diretório 'avatars' no mesmo pai do banco de dados ativo.
    Garante que o diretório exista antes de retornar seu caminho canônico resolvido.
    """
    configured = os.environ.get("CADERNO_AVATARS_DIR")
    if configured:
        path = Path(configured).expanduser()
        if not path.is_absolute():
            raise ValueError("CADERNO_AVATARS_DIR deve ser um caminho absoluto.")
        avatars_dir = path.resolve()
    elif _uses_root(database_path):
        return _root_subdir("avatars")
    else:
        base_db = database_path or get_database_path()
        avatars_dir = (base_db.parent / "avatars").resolve()

    avatars_dir.mkdir(parents=True, exist_ok=True)
    return avatars_dir


def get_app_base_url() -> str:
    """Retorna a URL base pública do Leitorum configurada no ambiente."""
    return os.environ.get("APP_BASE_URL", "https://leitorum.com").strip().rstrip("/")


# Configurações de Segurança e CORS (F0.6.9)
DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
DEFAULT_DEVELOPMENT_SESSION_SECRET = "caderno-secret-key-development-change-me"


def get_cors_allowed_origins() -> list[str]:
    """Retorna lista de origens autorizadas para CORS a partir de CADERNO_CORS_ORIGINS."""
    val = os.environ.get("CADERNO_CORS_ORIGINS", "").strip()
    if not val:
        return list(DEFAULT_CORS_ORIGINS)
    origins = [item.strip() for item in val.split(",") if item.strip()]
    # Nunca permitir '*' com credentials
    return [orig for orig in origins if orig != "*"]


def get_trusted_origins() -> list[str]:
    """Origens extras aceitas pela conferência de origem (F0.10.02), em LEITORUM_TRUSTED_ORIGINS, separadas por vírgula."""
    val = os.environ.get("LEITORUM_TRUSTED_ORIGINS", "")
    return [item.strip().rstrip("/") for item in val.split(",") if item.strip() and item.strip() != "*"]


DEFAULT_SECURITY_CONTACT = "https://github.com/AntonioBudal/CDL/security/advisories/new"


def get_security_contact() -> str:
    """Contato publicado em /.well-known/security.txt (RFC 9116); LEITORUM_SECURITY_CONTACT substitui o padrão."""
    return os.environ.get("LEITORUM_SECURITY_CONTACT", "").strip() or DEFAULT_SECURITY_CONTACT


def get_session_secret() -> str:
    """Retorna a chave secreta de sessão configurada no ambiente."""
    return os.environ.get("CADERNO_SESSION_SECRET", DEFAULT_DEVELOPMENT_SESSION_SECRET).strip()


def is_production_environment() -> bool:
    """Informa se a aplicação está operando em modo de produção explícito."""
    env = os.environ.get("ENVIRONMENT", "").strip().lower()
    return env in ("production", "prod")


def audit_session_secret() -> tuple[bool, str | None]:
    """Audita a segurança da chave de sessão configurada.
    
    Retorna (is_safe, warning_message). Se for chave padrão em produção ou chave curta (<16 chars), emite aviso.
    """
    secret = get_session_secret()
    if secret == DEFAULT_DEVELOPMENT_SESSION_SECRET:
        if is_production_environment():
            return False, "CADERNO_SESSION_SECRET está utilizando a chave padrão insegura em ambiente de produção!"
        return True, "CADERNO_SESSION_SECRET utilizando chave de desenvolvimento padrão."
    if len(secret) < 16:
        return False, "CADERNO_SESSION_SECRET é muito curta (menos de 16 caracteres); recomenda-se ao menos 32 caracteres."
    return True, None




# Digitalização de caderno (feature 086): motor de leitura em processo e ambiente próprios.
DIGITIZE_MAX_UPLOAD_BYTES: int = 20 * 1024 * 1024
DIGITIZE_MAX_PIXELS: int = 40_000_000
DIGITIZE_TIMEOUT_SECONDS: float = 120.0
# Pico de memória comprometida do motor mais 1 GiB de reserva, arredondado para cima em múltiplos de 256 MB
# (regra da feature 088). Feature 124: com os modelos de língua, o pico na página sintética de 12 MP ampliada 3×
# passou de 1 266 MB para 1 518 MB → 2 560 MB (antes 2 304 MB, com o pico de 1 205 MB da 088).
DEFAULT_DIGITIZE_MIN_FREE_MB: int = 2560
MOTOR_DIR: Path = BACKEND_DIR.parent / "motor"


def get_motor_python() -> Path:
    """Interpretador do motor: ``LEITORUM_MOTOR_PYTHON`` ou ``motor/.venv`` do projeto."""
    configured = os.environ.get("LEITORUM_MOTOR_PYTHON", "").strip()
    if configured:
        return Path(configured).expanduser()
    if os.name == "nt":
        return MOTOR_DIR / ".venv" / "Scripts" / "python.exe"
    return MOTOR_DIR / ".venv" / "bin" / "python"


def get_motor_config() -> Path:
    """Configuração do motor (leitor, SHA-256, licença, limiar): ``motor/config.json``."""
    return MOTOR_DIR / "config.json"


def get_digitize_min_free_bytes() -> int:
    """Memória mínima para iniciar uma leitura (``LEITORUM_DIGITIZE_MIN_FREE_MB``).

    Comparada com a memória comprometível disponível no Windows e com ``MemAvailable`` no Linux.
    """
    try:
        megabytes = int(os.environ.get("LEITORUM_DIGITIZE_MIN_FREE_MB", str(DEFAULT_DIGITIZE_MIN_FREE_MB)))
    except ValueError:
        megabytes = DEFAULT_DIGITIZE_MIN_FREE_MB
    return max(0, megabytes) * 1024 * 1024


# --- Cotas e retenção do cofre de imagens (feature 090-C) ------------------------------------------
# Diferente das demais variáveis, um valor inválido aqui não cai no padrão em silêncio: errar a cota ou a
# retenção não pode passar despercebido, então validate_media_settings() impede a partida.

GIB = 1024**3
MEDIA_INT_SETTINGS: dict[str, tuple[int, int, int | None]] = {
    # variável: (padrão, mínimo, máximo)
    "LEITORUM_USER_STORAGE_QUOTA_BYTES": (GIB, 1, None),
    "LEITORUM_GLOBAL_STORAGE_QUOTA_BYTES": (900 * GIB, 1, None),
    "LEITORUM_STORAGE_FREE_MARGIN_BYTES": (2 * GIB, 0, None),
    "LEITORUM_MEDIA_RETENTION_DAYS": (30, 1, 3650),
    "LEITORUM_MEDIA_COMPLETED_GRACE_DAYS": (7, 0, 3650),
    "LEITORUM_MEDIA_JOB_INTERVAL_HOURS": (6, 1, 720),
}


def _media_int(name: str) -> int:
    default, minimum, maximum = MEDIA_INT_SETTINGS[name]
    raw = os.environ.get(name, "").strip().replace("_", "")
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} deve ser um número inteiro (recebido: {raw!r}).") from None
    if value < minimum or (maximum is not None and value > maximum):
        limit = f"entre {minimum} e {maximum}" if maximum is not None else f"maior ou igual a {minimum}"
        raise ValueError(f"{name} deve ser {limit} (recebido: {value}).")
    return value


def get_user_storage_quota_bytes() -> int:
    return _media_int("LEITORUM_USER_STORAGE_QUOTA_BYTES")


def get_global_storage_quota_bytes() -> int:
    return _media_int("LEITORUM_GLOBAL_STORAGE_QUOTA_BYTES")


def get_storage_free_margin_bytes() -> int:
    return _media_int("LEITORUM_STORAGE_FREE_MARGIN_BYTES")


def get_media_retention_days() -> int:
    return _media_int("LEITORUM_MEDIA_RETENTION_DAYS")


def get_media_completed_grace_days() -> int:
    return _media_int("LEITORUM_MEDIA_COMPLETED_GRACE_DAYS")


def get_media_job_interval_hours() -> int:
    return _media_int("LEITORUM_MEDIA_JOB_INTERVAL_HOURS")


def get_media_delete_on_completed() -> bool:
    raw = os.environ.get("LEITORUM_MEDIA_DELETE_ON_COMPLETED", "").strip().lower()
    if not raw:
        return True
    if raw in ("1", "true", "yes", "sim", "on"):
        return True
    if raw in ("0", "false", "no", "nao", "não", "off"):
        return False
    raise ValueError(f"LEITORUM_MEDIA_DELETE_ON_COMPLETED deve ser true ou false (recebido: {raw!r}).")


def validate_media_settings() -> None:
    """Confere todas as configurações de cota e retenção; levanta ValueError com o nome da variável."""
    for name in MEDIA_INT_SETTINGS:
        _media_int(name)
    get_media_delete_on_completed()
    get_organizer_adapter_enabled()


# --- Adaptador do organizador (feature 091-C) ------------------------------------------------------
# Desligado por padrão (decisão do usuário depois da medição do EXP-025, F05): o estado continua sendo
# aprendido a cada registro, mas a sugestão só usa o adaptador com "on". Valor inválido impede a partida.


def get_organizer_adapter_enabled() -> bool:
    raw = os.environ.get("LEITORUM_ORGANIZER_ADAPTER", "").strip().lower()
    if raw in ("", "off"):
        return False
    if raw == "on":
        return True
    raise ValueError(f"LEITORUM_ORGANIZER_ADAPTER deve ser on ou off (recebido: {raw!r}).")
