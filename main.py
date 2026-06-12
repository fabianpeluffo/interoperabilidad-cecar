from fastapi import FastAPI, Response, Body, Request
from datetime import datetime
import requests
import xmltodict
import dicttoxml
import uvicorn

from database import engine, SessionLocal
from models import Base, Solicitud, Evento, ErrorCalidad
from quality import validar_estudiante
from xsd_validator import validar_xsd

app = FastAPI()

Base.metadata.create_all(bind=engine)

WEBHOOK_URL = "https://hook.us2.make.com/xaz67v3l36897atkjzo33505hcfnpggu"


def emitir_evento(nombre_evento, data):
    db = SessionLocal()

    evento = Evento(nombre=nombre_evento)

    db.add(evento)
    db.commit()

    payload = {"evento": nombre_evento, "fecha": str(datetime.now()), "data": data}

    try:
        requests.post(WEBHOOK_URL, json=payload)
    except:
        pass

    db.close()


def clasificar_solicitud(descripcion):
    descripcion = descripcion.lower()

    if len(descripcion) < 50:
        return "simple"

    if "explica" in descripcion:
        return "compleja"

    if "ejemplo" in descripcion:
        return "compleja"

    return "simple"


@app.get("/")
def home():
    return {"mensaje": "Middleware funcionando correctamente"}


@app.post("/solicitudes")
def crear_solicitud(solicitud: dict):
    db = SessionLocal()

    descripcion = solicitud.get("descripcion", "")

    tipo = clasificar_solicitud(descripcion)

    nueva = Solicitud(descripcion=descripcion, tipo=tipo)

    db.add(nueva)
    db.commit()

    emitir_evento("solicitud_creada", solicitud)

    emitir_evento("solicitud_clasificada", {"tipo": tipo})

    if tipo == "simple":
        db.close()

        return {"mensaje": "Respuesta directa enviada por el docente"}

    asesoria = {"fecha": str(datetime.now()), "estado": "programada"}

    emitir_evento("asesoria_programada", asesoria)

    db.close()

    return {"mensaje": "Se ha programado una asesoría", "asesoria": asesoria}


@app.get("/historial")
def historial():
    db = SessionLocal()

    solicitudes = db.query(Solicitud).all()

    resultado = []

    for s in solicitudes:
        resultado.append(
            {
                "id": s.id,
                "descripcion": s.descripcion,
                "tipo": s.tipo,
                "fecha": str(s.fecha),
            }
        )

    db.close()

    return resultado


@app.post("/validar-estudiante")
def validar(data: dict):
    errores = validar_estudiante(data)

    db = SessionLocal()

    for error in errores:
        db.add(ErrorCalidad(descripcion=error))

    db.commit()

    db.close()

    return {"errores": errores}


@app.get("/errores")
def ver_errores():
    db = SessionLocal()

    errores = db.query(ErrorCalidad).all()

    resultado = []

    for e in errores:
        resultado.append(
            {"id": e.id, "descripcion": e.descripcion, "fecha": str(e.fecha)}
        )

    db.close()

    return resultado


@app.get("/eventos")
def ver_eventos():
    db = SessionLocal()

    eventos = db.query(Evento).all()

    resultado = []

    for e in eventos:
        resultado.append({"id": e.id, "evento": e.nombre, "fecha": str(e.fecha)})

    db.close()

    return resultado

@app.post("/validar-xml")
def validar_xml(xml: str = Body(...)):

    resultado = validar_xsd(xml)

    return resultado

@app.post("/xml-json")
async def xml_json(request: Request):

    xml = await request.body()

    xml = xml.decode("utf-8")

    datos = xmltodict.parse(xml)

    return datos


@app.post("/json-xml")
def json_xml(data: dict):
    xml = dicttoxml.dicttoxml(data)

    return Response(content=xml, media_type="application/xml")


@app.get("/integracion")
def integracion():

    academico_xml = requests.get(
        "https://c8d5a277-85d9-4c40-81ac-595a047fc6e7-00-2skdnao0w6wi8.worf.replit.dev:3000/academico"
    ).text

    gestion_xml = requests.get(
        "https://c8d5a277-85d9-4c40-81ac-595a047fc6e7-00-2skdnao0w6wi8.worf.replit.dev:3000/gestion-estudiantil"
    ).text

    tutorias = requests.get(
        "https://c8d5a277-85d9-4c40-81ac-595a047fc6e7-00-2skdnao0w6wi8.worf.replit.dev:3000/tutorias"
    ).json()

    bienestar = requests.get(
        "https://c8d5a277-85d9-4c40-81ac-595a047fc6e7-00-2skdnao0w6wi8.worf.replit.dev:3000/bienestar"
    ).json()

    academico = xmltodict.parse(academico_xml)
    gestion = xmltodict.parse(gestion_xml)

    return {
        "academico": academico,
        "gestion_estudiantil": gestion,
        "tutorias": tutorias,
        "bienestar": bienestar
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
