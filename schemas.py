from pydantic import BaseModel, HttpUrl, ConfigDict
from datetime import datetime
from typing import List, Optional


# ---- Lo que el usuario ENVÍA para acortar una URL ----
class URLCreate(BaseModel):
    url_original: HttpUrl  # Pydantic valida automáticamente que sea una URL bien formada


# ---- Lo que la API RESPONDE al crear una URL corta ----
class URLResponse(BaseModel):
    codigo: str
    url_original: str
    url_corta: str
    fecha_creacion: datetime

    model_config = ConfigDict(from_attributes=True)


# ---- Detalle de un clic individual (para las stats) ----
class ClickDetail(BaseModel):
    timestamp: datetime
    ip: Optional[str]
    user_agent: Optional[str]
    referrer: Optional[str]

    model_config = ConfigDict(from_attributes=True)


# ---- Respuesta del endpoint de estadísticas ----
class StatsResponse(BaseModel):
    codigo: str
    url_original: str
    total_clicks: int
    clicks: List[ClickDetail]
