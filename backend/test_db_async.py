import os
import asyncio
import traceback

from dotenv import load_dotenv

# Intentar cargar .env con cp1252 si es necesario
try:
    load_dotenv(encoding="cp1252")
except TypeError:
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

import asyncpg

async def main():
    if not DATABASE_URL:
        print("DATABASE_URL no encontrada en el entorno")
        return
    try:
        conn = await asyncpg.connect(DATABASE_URL)
        server_enc = await conn.fetchval("SHOW SERVER_ENCODING")
        client_enc = await conn.fetchval("SHOW CLIENT_ENCODING")
        print("CONEXION EXITOSA con asyncpg")
        print("SERVER_ENCODING:", server_enc)
        print("CLIENT_ENCODING:", client_enc)
        await conn.close()
    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
