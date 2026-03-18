import pyodbc
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. Parámetros de conexión a SQL Server
SERVER = r"HECUVERAJU\SQLEXPRESS"
DATABASE = "MicroservicioDB" # Nombre de la base de datos que se creará
# "SQL Server" es el driver clásico preinstalado en Windows. 
# Si falla, puedes probar cambiándolo a "ODBC Driver 17 for SQL Server".
DRIVER = "SQL Server Native Client 11.0"

# 2. Crear la Base de Datos si no existe conectándose a la base 'master'
def create_database_if_not_exists():
    # Usamos Trusted_Connection=yes para la autenticación local de Windows
    conn_str = f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE=master;Trusted_Connection=yes;"
    try:
        # Autocommit es necesario para poder ejecutar la sentencia CREATE DATABASE
        conn = pyodbc.connect(conn_str, autocommit=True)
        cursor = conn.cursor()
        
        # Consultamos si la base de datos ya existe
        cursor.execute(f"SELECT name FROM sys.databases WHERE name = '{DATABASE}'")
        if not cursor.fetchone():
            print(f"Cambiando base de datos: Creando {DATABASE} por primera vez...")
            cursor.execute(f"CREATE DATABASE {DATABASE}")
        else:
            print(f"La base de datos '{DATABASE}' ya existe.")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print("Error al verificar/crear la base de datos. Verifica tu conexión a SQL Server:")
        print(e)

# Ejecutar la verificación e intento de creación al arrancar
create_database_if_not_exists()

# 3. Configurar SQLAlchemy (ORM)
# Construimos la URL de conexión para SQLAlchemy usando pyodbc
SQLALCHEMY_DATABASE_URL = f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver={DRIVER.replace(' ', '+')}&Trusted_Connection=yes"

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 4. Definir Modelo SQLAlchemy (Tabla en la Base de Datos)
class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    email = Column(String(100), unique=True, index=True)

# Crear las tablas automáticamente si no existen
Base.metadata.create_all(bind=engine)

# Iniciar la aplicación FastAPI
app = FastAPI(title="User Service con SQL Server")

# Dependencia para abrir y cerrar la sesión de BD en cada endpoint
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 5. Modelos Pydantic (Validación de entrada y salida JSON)
class UserCreate(BaseModel):
    name: str
    email: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    
    class Config:
        # Permite retornar datos de un modelo SQLAlchemy en vez de un diccionario
        from_attributes = True

# 6. Endpoints (Rutas)
@app.get("/")
def read_root():
    return {"service": "User-Service", "status": "online con SQL Server"}

@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Verificar si el email ya existe en SQL Server
    db_user = db.query(UserDB).filter(UserDB.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Crear el nuevo usuario en base al modelo ORM
    nuevo_usuario = UserDB(name=user.name, email=user.email)
    db.add(nuevo_usuario)
    db.commit() # Guardar permanentemente
    db.refresh(nuevo_usuario) # Refrescar para obtener el ID generado
    
    return nuevo_usuario

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    usuario = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado en la base de datos")
    return usuario

@app.get("/users/", response_model=list[UserResponse])
def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Devuelve todos los usuarios, con paginación opcional
    usuarios = db.query(UserDB).order_by(UserDB.id).offset(skip).limit(limit).all()
    return usuarios

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    # Buscar el usuario por ID
    usuario = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado en la base de datos")
    
    # Eliminar de la sesión y confirmar
    db.delete(usuario)
    db.commit()
    return {"message": f"Usuario con ID {user_id} eliminado exitosamente"}

# 7. Integración con Scalar (Para visualizar endpoints alternativo a Swagger)
@app.get("/scalar", include_in_schema=False)
def scalar_html():
    # Retornamos el un archivo HTML que carga Scalar apuntando a los esquemas de nuestra App
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
      <head>
        <title>Scalar API Reference - Microservicio</title>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>body { margin: 0; padding: 0; }</style>
      </head>
      <body>
        <script id="api-reference" data-url="/openapi.json"></script>
        <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
      </body>
    </html>
    """)