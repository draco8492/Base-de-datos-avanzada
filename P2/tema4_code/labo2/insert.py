from __future__ import annotations
import psycopg
from faker import Faker
from config import load_config
import time  
import random

# Configuración recomendada en el PDF para la Parte B
fake = Faker('es_ES') 
Faker.seed(33)

def insert_alumnos(total_alumnos: int, batch_size: int = 10000):
    """Inserta alumnos en lote siguiendo el estilo del laboratorio."""
    sql = "INSERT INTO alumnos(nombre, email) VALUES (%s, %s);"
    cfg = load_config()
    
    inicio = time.time()  # <--- DEBES DEFINIR INICIO AQUÍ
    
    print(f"Iniciando carga masiva de {total_alumnos} alumnos...")

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            for i in range(0, total_alumnos, batch_size):
                # Generación por lotes para no ser "patológico"
                lote = [
                    (fake.name(), fake.safe_email())
                    for _ in range(min(batch_size, total_alumnos - i))
                ]
                cur.executemany(sql, lote)
                conn.commit()
                
                if (i + batch_size) % 100000 == 0:
                    print(f"Progreso: {i + batch_size} alumnos insertados...")
    
    fin = time.time()
    print(f"Carga finalizada en {fin - inicio:.2f} segundos.")

def insert_profesores(total_profesores: int, batch_size: int = 10000):
    """Inserta profesores en lote siguiendo el estilo del laboratorio."""
    sql = "INSERT INTO profesores(nombre) VALUES (%s);"
    cfg = load_config()
    
    inicio = time.time()  # <--- DEBES DEFINIR INICIO AQUÍ
    
    print(f"Iniciando carga masiva de {total_profesores} profesores...")

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            for i in range(0, total_profesores, batch_size):
                # Generación por lotes para no ser "patológico"
                lote = [
                    (fake.name(),)
                    for _ in range(min(batch_size, total_profesores - i))
                ]
                cur.executemany(sql, lote)
                conn.commit()
                
                if (i + batch_size) % 100000 == 0:
                    print(f"Progreso: {i + batch_size} profesores insertados...")
    
    fin = time.time()
    print(f"Carga finalizada en {fin - inicio:.2f} segundos.")

def insert_clases(total_clases: int, batch_size: int = 10000):
    cfg = load_config()
    inicio = time.time()

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT profesor_id FROM profesores;")
            profesor_id = [row[0] for row in cur.fetchall()]
    if not profesor_id:
        print("Error: No hay profesores en la base de datos.")
        return
    sql = "INSERT INTO clases(nombre, profesor_id) VALUES (%s, %s);"

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            for i in range(0, total_clases, batch_size):
                lote = []
                for _ in range(min(total_clases - i, batch_size)):
                    nombre_clase = f"Clase {fake.job()}"
                    profesor = random.choice(profesor_id)
                    lote.append((nombre_clase, profesor))
                cur.executemany(sql, lote)
                conn.commit()
                if (i + batch_size) % 100000 == 0:
                    print(f"Progreso: {i + batch_size} clases insertadas...")
    fin = time.time()
    print(f"Carga finalizada en {fin - inicio:.2f} segundos.")

def insert_matriculas(total_matriculas: int, batch_size: int = 50000):
    cfg = load_config()
    inicio = time.time()
    
    # 1. Extraer IDs (Personaliza 'clases' y 'alumnos' según tus nombres)
    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT alumno_id FROM alumnos;")
            alumno_ids = [row[0] for row in cur.fetchall()]
            cur.execute("SELECT clase_id FROM clases;") 
            clase_ids = [row[0] for row in cur.fetchall()]
            
    if not alumno_ids or not clase_ids:
        print("Error: Faltan datos en las tablas maestras.")
        return

    # 2. SQL con gestión de duplicados aleatorios
    sql = "INSERT INTO matriculas (clase_id, alumno_id) VALUES (%s, %s) ON CONFLICT DO NOTHING;"
    
    print(f"Iniciando carga masiva de {total_matriculas} registros...")

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            for i in range(0, total_matriculas, batch_size):
                # Generación del lote (Batching)
                lote = [
                    (random.choice(clase_ids), random.choice(alumno_ids))
                    for _ in range(min(batch_size, total_matriculas - i))
                ]
                
                cur.executemany(sql, lote)
                conn.commit() # Un commit por lote para no ser "patológico"
                
                if (i + batch_size) % 500000 == 0:
                    print(f"Progreso: {min(i + batch_size, total_matriculas)} matriculas procesadas...")

    fin = time.time()
    print(f"Carga finalizada en {fin - inicio:.2f} segundos.")

if __name__ == "__main__":
    # Ajusta estas llamadas según los objetivos de tu práctica personalizada
    # insert_profesores(10000)
    # insert_alumnos(1000000)
    # insert_clases(150000)
    insert_matriculas(177)