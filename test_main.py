import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
 
from main import app
from database import Base, get_db
 
# ---- Base de datos separada, solo para tests (no toca acortador.db) ----
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 
 
def override_get_db():
    """
    Reemplaza la dependencia get_db real por una que usa test.db
    en vez de acortador.db, así los tests no ensucian tu base real.
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
 
 
app.dependency_overrides[get_db] = override_get_db
 
 
@pytest.fixture(autouse=True)
def limpiar_base_de_datos():
    """
    Se ejecuta antes de CADA test: crea las tablas limpias
    y las borra al terminar, para que los tests no se interfieran entre sí.
    """
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
 
 
client = TestClient(app)
 
 
def test_acortar_url_valida():
    """POST /shorten con una URL válida debe devolver 200 y un código."""
    response = client.post("/shorten", json={"url_original": "https://www.google.com"})
    assert response.status_code == 200
    data = response.json()
    assert "codigo" in data
    assert len(data["codigo"]) == 6
    assert data["url_original"] == "https://www.google.com/"
 
 
def test_acortar_url_invalida():
    """POST /shorten con algo que no es una URL debe devolver 422."""
    response = client.post("/shorten", json={"url_original": "esto-no-es-una-url"})
    assert response.status_code == 422
 
 
def test_redireccion_funciona():
    """GET /{codigo} de un código válido debe redirigir (307) a la URL original."""
    crear = client.post("/shorten", json={"url_original": "https://www.python.org"})
    codigo = crear.json()["codigo"]
 
    response = client.get(f"/{codigo}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "https://www.python.org/"
 
 
def test_codigo_inexistente_da_404():
    """GET /{codigo} con un código que no existe debe devolver 404."""
    response = client.get("/codigoquenoexiste", follow_redirects=False)
    assert response.status_code == 404
 
 
def test_stats_cuenta_clicks_correctamente():
    """Después de 2 redirecciones, /stats debe mostrar total_clicks = 2."""
    crear = client.post("/shorten", json={"url_original": "https://www.wikipedia.org"})
    codigo = crear.json()["codigo"]
 
    # Simulamos 2 clics
    client.get(f"/{codigo}", follow_redirects=False)
    client.get(f"/{codigo}", follow_redirects=False)
 
    stats = client.get(f"/stats/{codigo}")
    assert stats.status_code == 200
    data = stats.json()
    assert data["total_clicks"] == 2
    assert len(data["clicks"]) == 2
 
 
def test_stats_codigo_inexistente_da_404():
    """GET /stats/{codigo} con un código inexistente debe devolver 404."""
    response = client.get("/stats/codigoquenoexiste")
    assert response.status_code == 404

