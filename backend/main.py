from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

app = FastAPI()

# Permitir que el login HTML se comunique con FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def inicio():
    return {
        "mensaje": "Backend funcionando correctamente"
    }


@app.post("/api/login")
def login(datos: dict, db: Session = Depends(get_db)):

    correo = datos.get("correo")
    password = datos.get("password")

    if not correo or not password:
        raise HTTPException(
            status_code=400,
            detail="Correo y contraseña son obligatorios"
        )

    consulta = text("""
        SELECT *
        FROM usuarios
        WHERE correo = :correo
    """)

    usuario = db.execute(
        consulta,
        {"correo": correo}
    ).fetchone()

    if not usuario:
        raise HTTPException(
            status_code=401,
            detail="Correo o contraseña incorrectos"
        )

    if usuario.contrasena != password:
        raise HTTPException(
            status_code=401,
            detail="Correo o contraseña incorrectos"
        )

    return {
        "mensaje": "Login correcto",
        "codigo": usuario.codigo,
        "nombre": usuario.nombres_y_apellidos,
        "correo": usuario.correo
    }
    
@app.post("/api/asistencia")
def registrar_asistencia(datos: dict, db: Session = Depends(get_db)):

    codigo_alumno = datos.get("codigo_alumno")
    codigo_semana = datos.get("codigo_semana")
    estado = datos.get("estado")

    # ==========================================
    # VALIDAR DATOS
    # ==========================================

    if not codigo_alumno:
        raise HTTPException(
            status_code=400,
            detail="Falta el código del alumno"
        )

    if not codigo_semana:
        raise HTTPException(
            status_code=400,
            detail="Falta el código de la semana"
        )

    if estado not in ["A", "T", "F"]:
        raise HTTPException(
            status_code=400,
            detail="La condición debe ser A, T o F"
        )


    # ==========================================
    # CÓDIGOS DE SEMANA
    # ==========================================

    codigos_semana = {
        "4829": "sem_1",
        "7153": "sem_2",
        "3902": "sem_3",
        "8410": "sem_4",
        "6291": "sem_5",
        "1048": "sem_6",
        "9357": "sem_7",
        "2764": "sem_8",
        "8132": "sem_9",
        "4390": "sem_10",
        "6925": "sem_11",
        "1578": "sem_12",
        "9043": "sem_13",
        "3217": "sem_14",
        "7861": "sem_15",
        "5086": "sem_16"
    }


    # ==========================================
    # BUSCAR LA COLUMNA CORRESPONDIENTE
    # ==========================================

    columna_semana = codigos_semana.get(str(codigo_semana).strip())

    if not columna_semana:
        raise HTTPException(
            status_code=400,
            detail="Código de semana inválido"
        )


    # ==========================================
    # ACTUALIZAR ASISTENCIA
    # ==========================================

    consulta = text(f"""
        UPDATE asistencias
        SET {columna_semana} = :estado
        WHERE codigo = :codigo_alumno
    """)

    resultado = db.execute(
        consulta,
        {
            "estado": estado,
            "codigo_alumno": codigo_alumno
        }
    )

    db.commit()


    # ==========================================
    # COMPROBAR QUE EL ALUMNO EXISTE
    # ==========================================

    if resultado.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el alumno"
        )


    # ==========================================
    # RESPUESTA
    # ==========================================

    return {
        "mensaje": "Asistencia registrada correctamente",
        "codigo_alumno": codigo_alumno,
        "codigo_semana": codigo_semana,
        "semana": columna_semana,
        "estado": estado
    }

@app.get("/api/asistencia/{codigo_alumno}")
def obtener_asistencia(
    codigo_alumno: str,
    db: Session = Depends(get_db)
):

    consulta = text("""
        SELECT
            sem_1,
            sem_2,
            sem_3,
            sem_4,
            sem_5,
            sem_6,
            sem_7,
            sem_8,
            sem_9,
            sem_10,
            sem_11,
            sem_12,
            sem_13,
            sem_14,
            sem_15,
            sem_16
        FROM asistencias
        WHERE codigo = :codigo_alumno
    """)

    resultado = db.execute(
        consulta,
        {"codigo_alumno": codigo_alumno}
    ).fetchone()

    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el alumno"
        )

    return {
        "sem_1": resultado.sem_1,
        "sem_2": resultado.sem_2,
        "sem_3": resultado.sem_3,
        "sem_4": resultado.sem_4,
        "sem_5": resultado.sem_5,
        "sem_6": resultado.sem_6,
        "sem_7": resultado.sem_7,
        "sem_8": resultado.sem_8,
        "sem_9": resultado.sem_9,
        "sem_10": resultado.sem_10,
        "sem_11": resultado.sem_11,
        "sem_12": resultado.sem_12,
        "sem_13": resultado.sem_13,
        "sem_14": resultado.sem_14,
        "sem_15": resultado.sem_15,
        "sem_16": resultado.sem_16
    }
    
# ==========================================
# REGISTRAR NOTA DE PARTICIPACIÓN / EXPOSICIÓN
# ==========================================

@app.post("/api/notas")
def registrar_nota(datos: dict, db: Session = Depends(get_db)):

    codigo_alumno = datos.get("codigo_alumno")
    semana = datos.get("semana")
    tipo = datos.get("tipo")
    nota = datos.get("nota")

    # ==========================================
    # VALIDAR DATOS
    # ==========================================

    if not codigo_alumno:
        raise HTTPException(
            status_code=400,
            detail="Falta el código del alumno"
        )

    if semana is None:
        raise HTTPException(
            status_code=400,
            detail="Falta la semana"
        )

    if tipo not in ["participacion", "exposicion"]:
        raise HTTPException(
            status_code=400,
            detail="Tipo de evaluación inválido"
        )

    if nota is None or nota == "":
        raise HTTPException(
            status_code=400,
            detail="Falta la nota"
        )

    # Convertir nota a número
    try:
        nota = float(nota)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="La nota debe ser un número"
        )

    # ==========================================
    # VALIDAR SEMANA
    # ==========================================

    try:
        semana = int(semana)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="La semana no es válida"
        )

    if semana < 1 or semana > 16:
        raise HTTPException(
            status_code=400,
            detail="La semana debe estar entre 1 y 16"
        )

    # ==========================================
    # VALIDAR NOTA
    # ==========================================

    if nota < 0 or nota > 20:
        raise HTTPException(
            status_code=400,
            detail="La nota debe estar entre 0 y 20"
        )

    # ==========================================
    # DETERMINAR TABLA
    # ==========================================

    if tipo == "participacion":
        tabla = "participacion"
    else:
        tabla = "exposicion"

    # ==========================================
    # DETERMINAR COLUMNA
    # ==========================================

    columna = f"sem_{semana}"

    # ==========================================
    # GUARDAR NOTA
    # ==========================================

    consulta = text(f"""
        UPDATE {tabla}
        SET {columna} = :nota
        WHERE codigo = :codigo_alumno
    """)

    resultado = db.execute(
        consulta,
        {
            "nota": nota,
            "codigo_alumno": codigo_alumno
        }
    )

    db.commit()

    # ==========================================
    # COMPROBAR ALUMNO
    # ==========================================

    if resultado.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el alumno en la tabla de notas"
        )

    # ==========================================
    # RESPUESTA
    # ==========================================

    return {
        "mensaje": "Nota registrada correctamente",
        "codigo_alumno": codigo_alumno,
        "semana": semana,
        "tipo": tipo,
        "nota": nota
    }


# ==========================================
# OBTENER NOTAS DEL ALUMNO
# ==========================================

@app.get("/api/notas/{codigo_alumno}")
def obtener_notas(
    codigo_alumno: str,
    db: Session = Depends(get_db)
):

    # ==========================================
    # PARTICIPACIÓN
    # ==========================================

    consulta_participacion = text("""
        SELECT
            sem_1,
            sem_2,
            sem_3,
            sem_4,
            sem_5,
            sem_6,
            sem_7,
            sem_8,
            sem_9,
            sem_10,
            sem_11,
            sem_12,
            sem_13,
            sem_14,
            sem_15,
            sem_16
        FROM participacion
        WHERE codigo = :codigo_alumno
    """)

    participacion = db.execute(
        consulta_participacion,
        {"codigo_alumno": codigo_alumno}
    ).fetchone()

    # ==========================================
    # EXPOSICIÓN
    # ==========================================

    consulta_exposicion = text("""
        SELECT
            sem_1,
            sem_2,
            sem_3,
            sem_4,
            sem_5,
            sem_6,
            sem_7,
            sem_8,
            sem_9,
            sem_10,
            sem_11,
            sem_12,
            sem_13,
            sem_14,
            sem_15,
            sem_16
        FROM exposicion
        WHERE codigo = :codigo_alumno
    """)

    exposicion = db.execute(
        consulta_exposicion,
        {"codigo_alumno": codigo_alumno}
    ).fetchone()

    # ==========================================
    # COMPROBAR
    # ==========================================

    if not participacion and not exposicion:
        raise HTTPException(
            status_code=404,
            detail="No se encontraron notas del alumno"
        )

    # ==========================================
    # RESPUESTA
    # ==========================================

    return {
        "participacion": {
            "sem_1": participacion.sem_1 if participacion else None,
            "sem_2": participacion.sem_2 if participacion else None,
            "sem_3": participacion.sem_3 if participacion else None,
            "sem_4": participacion.sem_4 if participacion else None,
            "sem_5": participacion.sem_5 if participacion else None,
            "sem_6": participacion.sem_6 if participacion else None,
            "sem_7": participacion.sem_7 if participacion else None,
            "sem_8": participacion.sem_8 if participacion else None,
            "sem_9": participacion.sem_9 if participacion else None,
            "sem_10": participacion.sem_10 if participacion else None,
            "sem_11": participacion.sem_11 if participacion else None,
            "sem_12": participacion.sem_12 if participacion else None,
            "sem_13": participacion.sem_13 if participacion else None,
            "sem_14": participacion.sem_14 if participacion else None,
            "sem_15": participacion.sem_15 if participacion else None,
            "sem_16": participacion.sem_16 if participacion else None
        },

        "exposicion": {
            "sem_1": exposicion.sem_1 if exposicion else None,
            "sem_2": exposicion.sem_2 if exposicion else None,
            "sem_3": exposicion.sem_3 if exposicion else None,
            "sem_4": exposicion.sem_4 if exposicion else None,
            "sem_5": exposicion.sem_5 if exposicion else None,
            "sem_6": exposicion.sem_6 if exposicion else None,
            "sem_7": exposicion.sem_7 if exposicion else None,
            "sem_8": exposicion.sem_8 if exposicion else None,
            "sem_9": exposicion.sem_9 if exposicion else None,
            "sem_10": exposicion.sem_10 if exposicion else None,
            "sem_11": exposicion.sem_11 if exposicion else None,
            "sem_12": exposicion.sem_12 if exposicion else None,
            "sem_13": exposicion.sem_13 if exposicion else None,
            "sem_14": exposicion.sem_14 if exposicion else None,
            "sem_15": exposicion.sem_15 if exposicion else None,
            "sem_16": exposicion.sem_16 if exposicion else None
        }
    }
    
# ==========================================
# OBTENER RESUMEN ACADÉMICO
# ==========================================

@app.get("/api/resumen/{codigo_alumno}")
def obtener_resumen(
    codigo_alumno: str,
    db: Session = Depends(get_db)
):

    # ==========================================
    # OBTENER TODAS LAS NOTAS DE PARTICIPACIÓN
    # Y EXPOSICIÓN
    # ==========================================

    consulta_notas = text("""
        SELECT valor
        FROM (
            SELECT unnest(ARRAY[
                sem_1, sem_2, sem_3, sem_4,
                sem_5, sem_6, sem_7, sem_8,
                sem_9, sem_10, sem_11, sem_12,
                sem_13, sem_14, sem_15, sem_16
            ]) AS valor
            FROM participacion
            WHERE codigo = :codigo_alumno

            UNION ALL

            SELECT unnest(ARRAY[
                sem_1, sem_2, sem_3, sem_4,
                sem_5, sem_6, sem_7, sem_8,
                sem_9, sem_10, sem_11, sem_12,
                sem_13, sem_14, sem_15, sem_16
            ]) AS valor
            FROM exposicion
            WHERE codigo = :codigo_alumno
        ) AS todas_las_notas
        WHERE valor IS NOT NULL
    """)

    notas = db.execute(
        consulta_notas,
        {"codigo_alumno": codigo_alumno}
    ).fetchall()


    # ==========================================
    # CALCULAR PROMEDIO DE PRÁCTICAS
    # ==========================================

    if notas:

        suma_notas = sum(float(fila.valor) for fila in notas)

        cantidad_notas = len(notas)

        promedio_practicas = suma_notas / cantidad_notas

    else:

        promedio_practicas = None


    # ==========================================
    # OBTENER EXAMEN PARCIAL Y FINAL
    # ==========================================

    consulta_evaluaciones = text("""
        SELECT
            exm_parcial,
            exm_final
        FROM evaluaciones
        WHERE codigo = :codigo_alumno
    """)

    evaluaciones = db.execute(
        consulta_evaluaciones,
        {"codigo_alumno": codigo_alumno}
    ).fetchone()


    # ==========================================
    # OBTENER NOTAS DE EXAMEN
    # ==========================================

    if evaluaciones:

        exm_parcial = evaluaciones.exm_parcial
        exm_final = evaluaciones.exm_final

    else:

        exm_parcial = None
        exm_final = None


    # ==========================================
    # CALCULAR PROMEDIO ACTUAL
    # ==========================================

    if (
        promedio_practicas is not None
        and exm_parcial is not None
        and exm_final is not None
    ):

        promedio_actual = (
            (promedio_practicas * 0.40)
            + (float(exm_parcial) * 0.30)
            + (float(exm_final) * 0.30)
        )

    else:

        promedio_actual = None


    # ==========================================
    # RESPUESTA
    # ==========================================

    return {
        "promedio_practicas": promedio_practicas,
        "exm_parcial": exm_parcial,
        "exm_final": exm_final,
        "promedio_actual": promedio_actual
    }    