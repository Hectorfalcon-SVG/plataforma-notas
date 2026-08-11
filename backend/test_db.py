from database import engine
import traceback

try:
    with engine.connect() as connection:
        print("CONEXION EXITOSA A POSTGRESQL")

except Exception:
    print("ERROR DE CONEXION:")
    traceback.print_exc()