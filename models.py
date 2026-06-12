from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

Base = declarative_base()

class Solicitud(Base):

    __tablename__ = "solicitudes"

    id = Column(Integer, primary_key=True, index=True)

    descripcion = Column(String)

    tipo = Column(String)

    fecha = Column(DateTime, default=datetime.now)


class Evento(Base):

    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True)

    nombre = Column(String)

    fecha = Column(DateTime, default=datetime.now)


class ErrorCalidad(Base):

    __tablename__ = "errores"

    id = Column(Integer, primary_key=True, index=True)

    descripcion = Column(String)

    fecha = Column(DateTime, default=datetime.now)