from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import engine, get_db, Base
from models import URL, Click
from schemas import URLCreate, URLResponse, StatsResponse, ClickDetail
from utils import generar_codigo_unico

# Esto crea las tablas en la base de datos si todavía no existen
# (lee las clases de models.py y genera el SQL automáticamente)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Acortador de URLs con Analítica")

# Cambia esto por tu dominio real cuando despliegues en Render
DOMINIO_BASE = "https://acortador-urls-eepy.onrender.com"


@app.post("/shorten", response_model=URLResponse)
def acortar_url(datos: URLCreate, db: Session = Depends(get_db)):
    """
    Recibe una URL larga y devuelve una versión corta.
    """
    codigo = generar_codigo_unico(db)

    nueva_url = URL(
        codigo=codigo,
        url_original=str(datos.url_original)
    )
    db.add(nueva_url)
    db.commit()
    db.refresh(nueva_url)  # trae de vuelta los campos generados por la BD (id, fecha_creacion)

    return URLResponse(
        codigo=nueva_url.codigo,
        url_original=nueva_url.url_original,
        url_corta=f"{DOMINIO_BASE}/{nueva_url.codigo}",
        fecha_creacion=nueva_url.fecha_creacion
    )


@app.get("/{codigo}")
def redirigir(codigo: str, request: Request, db: Session = Depends(get_db)):
    """
    Redirige al usuario a la URL original y registra el clic.
    """
    url_obj = db.query(URL).filter(URL.codigo == codigo).first()

    if not url_obj:
        raise HTTPException(status_code=404, detail="Código no encontrado")

    # Registrar el clic con la metadata del request
    nuevo_click = Click(
        url_id=url_obj.id,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer")
    )
    db.add(nuevo_click)
    db.commit()

    return RedirectResponse(url=url_obj.url_original, status_code=307)


@app.get("/stats/{codigo}", response_model=StatsResponse)
def obtener_stats(codigo: str, db: Session = Depends(get_db)):
    """
    Devuelve el total de clics y el detalle de cada uno para un código dado.
    """
    url_obj = db.query(URL).filter(URL.codigo == codigo).first()

    if not url_obj:
        raise HTTPException(status_code=404, detail="Código no encontrado")

    total = db.query(func.count(Click.id)).filter(Click.url_id == url_obj.id).scalar()

    # Convertimos cada Click (objeto de la base de datos) a ClickDetail (schema de la API)
    # de forma explícita, uno por uno, en vez de dejar que la conversión sea automática.
    clicks_detalle = [
        ClickDetail(
            timestamp=click.timestamp,
            ip=click.ip,
            user_agent=click.user_agent,
            referrer=click.referrer
        )
        for click in url_obj.clicks
    ]

    return StatsResponse(
        codigo=url_obj.codigo,
        url_original=url_obj.url_original,
        total_clicks=total,
        clicks=clicks_detalle
    )
