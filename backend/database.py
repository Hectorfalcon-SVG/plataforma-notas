# coding: utf-8
import os

from dotenv import load_dotenv
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base


def _load_env_flexible():
    # Intentar usar python-dotenv con encoding cp1252 cuando sea posible.
    try:
        load_dotenv(encoding="cp1252")
        return
    except TypeError:
        # carga sin el parámetro (versiones antiguas)
        try:
            load_dotenv()
            return
        except Exception:
            pass
    except Exception:
        # Puede lanzar UnicodeDecodeError u otros errores; seguiremos al fallback manual.
        pass

    # Fallback manual: leer .env con cp1252 y volcar variables a os.environ
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        try:
            with env_path.open("r", encoding="cp1252") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        k, v = line.split("=", 1)
                        k = k.strip()
                        v = v.strip().strip('"').strip("'")
                        os.environ.setdefault(k, v)
        except Exception:
            # Si tampoco se puede leer, dejamos que falle más adelante con un mensaje claro.
            pass


_load_env_flexible()

DATABASE_URL = os.getenv("DATABASE_URL")
# DATABASE_URL cargada desde .env / entorno

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL no está configurada. Crea un archivo .env con DATABASE_URL=... "
        "o exporta la variable de entorno antes de ejecutar la aplicación."
    )

# Forzar variable de entorno PGCLIENTENCODING para pedir a libpq usar LATIN1
# si el servidor devuelve mensajes en esa codificación.
os.environ.setdefault("PGCLIENTENCODING", "LATIN1")

# Habilita pool_pre_ping para evitar errores por conexiones inactivas
# Añadir `options` para forzar `client_encoding` al iniciar la sesión si libpq
# no respeta PGCLIENTENCODING previamente establecido.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"options": "-c client_encoding=LATIN1"},
)

# Si el servidor Postgres usa una codificación legacy (por ejemplo latin1/latin9),
# forzamos el client_encoding en la conexión para evitar UnicodeDecodeError al
# decodificar mensajes del servidor.
try:
    @event.listens_for(engine, "connect")
    def _set_client_encoding(dbapi_connection, connection_record):
        try:
            dbapi_connection.set_client_encoding("LATIN1")
        except Exception:
            # Si no es psycopg2 o no soporta el método, ignorar.
            pass
except Exception:
    pass

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()