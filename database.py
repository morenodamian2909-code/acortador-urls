from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
 
# URL de conexión: SQLite guarda todo en un archivo local llamado acortador.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./acortador.db"
 
# El "engine" es el objeto que administra la conexión real con la base de datos
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # necesario solo para SQLite + FastAPI
)
 
# SessionLocal es una "fábrica" de sesiones: cada request va a pedir su propia sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 
# Base es la clase de la que van a heredar todos nuestros modelos (tablas)
Base = declarative_base()
 
 
def get_db():
    """
    Esta función se la vamos a pasar a FastAPI como 'dependencia'.
    Abre una sesión, la entrega, y se asegura de cerrarla al terminar
    (incluso si hubo un error en el medio).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

