def validar_estudiante(data):

  errores = []

  if not data.get("codigo"):
    errores.append("Código de estudiante obligatorio")

  correo = data.get("correo", "")

  if "@cecar.edu.co" not in correo:
    errores.append("Correo institucional inválido")

  if not data.get("nombre"):
    errores.append("Nombre obligatorio")

  if not data.get("programa"):
    errores.append("Programa obligatorio")

  return errores