import random
import string
from sqlalchemy.orm import Session
from models import URL
 
# Caracteres permitidos: letras (mayúsculas + minúsculas) y números
CARACTERES = string.ascii_letters + string.digits
LARGO_CODIGO = 6
 
 
def generar_codigo(largo: int = LARGO_CODIGO) -> str:
    """
    Genera una cadena aleatoria de 'largo' caracteres,
    usando letras y números. Ej: 'aB3xZ9'
    """
    return "".join(random.choices(CARACTERES, k=largo))
 
 
def generar_codigo_unico(db: Session) -> str:
    """
    Genera un código y verifica en la base de datos que no exista ya.
    Si por mala suerte choca con uno existente, genera otro.
    Con 62 caracteres posibles y 6 de largo, hay ~56 mil millones
    de combinaciones, así que las colisiones son extremadamente raras.
    """
    while True:
        codigo = generar_codigo()
        existe = db.query(URL).filter(URL.codigo == codigo).first()
        if not existe:
            return codigo

