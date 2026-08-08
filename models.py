from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
 
 
class URL(Base):
    __tablename__ = "urls"
 
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True, index=True)  # ej: "abc123"
    url_original = Column(String, nullable=False)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
 
    # Relación uno-a-muchos: una URL puede tener muchos clics
    clicks = relationship("Click", back_populates="url")
 
 
class Click(Base):
    __tablename__ = "clicks"
 
    id = Column(Integer, primary_key=True, index=True)
    url_id = Column(Integer, ForeignKey("urls.id"))  # apunta a la URL que fue clickeada
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    ip = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    referrer = Column(String, nullable=True)
 
    # El lado inverso de la relación
    url = relationship("URL", back_populates="clicks")

