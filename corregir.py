"""
Corrección automática de los 3 endpoints del examen.

Uso (con el backend del alumno corriendo):
    python corregir.py                         -> usa http://localhost:8000
    python corregir.py http://localhost:8000

Cada caso suma 1 punto. Al final muestra el puntaje por endpoint.
Crea datos de prueba en la base del alumno (clientes y reservas).
"""
import json
import random
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta

API = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
VERDE, ROJO, FIN = "\033[32m", "\033[31m", "\033[0m"
if sys.platform == "win32":
    import os
    os.system("")  # habilita los colores en la consola de Windows

resultados = []


def llamar(metodo, ruta, body=None):
    datos = None if body is None else json.dumps(body).encode()
    pedido = urllib.request.Request(f"{API}{ruta}", data=datos, method=metodo,
                                    headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(pedido, timeout=10) as r:
            status, texto = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        status, texto = e.code, e.read().decode()
    except Exception as e:  # noqa: BLE001
        return 0, {"message": str(e)}
    try:
        return status, json.loads(texto) if texto else None
    except ValueError:
        return status, None


class Falla(Exception):
    pass


def esperar(respuesta, status):
    codigo, json_ = respuesta
    if codigo != status:
        mensaje = json_.get("message") if isinstance(json_, dict) else None
        raise Falla(f"esperaba {status}, devolvió {codigo}" + (f" ({mensaje})" if mensaje else ""))
    # Un 404 sin "message" es "la ruta no existe", no "el recurso no existe".
    if status == 404 and not (isinstance(json_, dict) and json_.get("message")):
        raise Falla("404 sin 'message': la ruta no existe en el backend")
    return json_


def chequear(condicion, detalle):
    if not condicion:
        raise Falla(detalle)


def caso(endpoint, descripcion):
    def decorador(fn):
        try:
            fn()
            ok, detalle = True, ""
        except Falla as e:
            ok, detalle = False, str(e)
        except Exception as e:  # noqa: BLE001
            ok, detalle = False, f"{type(e).__name__}: {e}"
        resultados.append((endpoint, ok))
        marca = f"{VERDE}✔{FIN}" if ok else f"{ROJO}✘{FIN}"
        print(f"  {marca} {descripcion}" + ("" if ok else f"  -> {detalle}"))
        return fn
    return decorador


def iguales(a, b):
    return a is not None and abs(float(a) - float(b)) < 0.005


# ---------------------------------------------------------------------------
codigo, canchas = llamar("GET", "/api/canchas/")
if codigo != 200:
    print(f"No se pudo conectar con el backend en {API}.")
    sys.exit(1)
_, clientes_base = llamar("GET", "/api/clientes/")
cancha = {c["nombre"]: c for c in canchas}
c1, c2, c3 = cancha["Cancha 1"], cancha["Cancha 2"], cancha["Cancha Grande"]
sufijo = f"{int(time.time())}{random.randint(100, 999)}"
estado = {}

# Fecha lejana distinta en cada corrida, para no chocar con reservas de corridas anteriores.
dia = date.today() + timedelta(days=random.randint(30, 900))

# ---------------------------------------------------------------------------
print("\n1) POST /api/clientes")
E1 = "1. Alta de cliente"


@caso(E1, "Crea un cliente válido (201 + datos + id)")
def _():
    j = esperar(llamar("POST", "/api/clientes/", {
        "nombre": "Lucía Fernández", "email": f"lucia{sufijo}@example.com", "telefono": "11 4444-0000"}), 201)
    chequear(isinstance(j, dict) and j.get("id"), "la respuesta no trae id")
    chequear(j.get("email") == f"lucia{sufijo}@example.com" and j.get("nombre") == "Lucía Fernández",
             f"datos incorrectos: {j}")
    chequear(j.get("fecha_registro"), "falta fecha_registro")
    estado["cliente"] = j


@caso(E1, "Queda guardado (GET /api/clientes/{id})")
def _():
    chequear("cliente" in estado, "no se creó en el caso anterior")
    j = esperar(llamar("GET", f"/api/clientes/{estado['cliente']['id']}"), 200)
    chequear(j["email"] == estado["cliente"]["email"], "no coincide el email guardado")


@caso(E1, "Email repetido -> 409")
def _():
    esperar(llamar("POST", "/api/clientes/", {
        "nombre": "Otro", "email": "juan.perez@example.com", "telefono": "11 4444-1111"}), 409)


@caso(E1, "Email repetido con mayúsculas -> 409")
def _():
    esperar(llamar("POST", "/api/clientes/", {
        "nombre": "Otro", "email": "Juan.Perez@Example.com", "telefono": "11 4444-1111"}), 409)


@caso(E1, "Guarda el email en minúsculas y sin espacios")
def _():
    j = esperar(llamar("POST", "/api/clientes/", {
        "nombre": "Martín Ruiz", "email": f"  Martin.Ruiz{sufijo}@Example.COM ", "telefono": "11 4444-2222"}), 201)
    esperado = f"martin.ruiz{sufijo}@example.com"
    chequear(j.get("email") == esperado, f"esperaba '{esperado}', devolvió '{j.get('email')}'")


@caso(E1, "Validaciones del schema: nombre corto, email inválido o falta el teléfono -> 422")
def _():
    esperar(llamar("POST", "/api/clientes/", {"nombre": "A", "email": f"a{sufijo}@example.com", "telefono": "11 4444-3333"}), 422)
    esperar(llamar("POST", "/api/clientes/", {"nombre": "Ana Gómez", "email": "no-es-un-email", "telefono": "11 4444-3333"}), 422)
    esperar(llamar("POST", "/api/clientes/", {"nombre": "Ana Gómez", "email": f"b{sufijo}@example.com"}), 422)


# ---------------------------------------------------------------------------
print("\n2) POST /api/reservas")
E2 = "2. Crear reserva"
cliente_id = estado.get("cliente", {}).get("id") or clientes_base[0]["id"]


def reservar(cancha_id, fecha, hora, horas, cli=None):
    return llamar("POST", "/api/reservas/", {
        "cancha_id": cancha_id, "cliente_id": cli or cliente_id,
        "fecha": fecha.isoformat(), "hora_inicio": hora, "duracion_horas": horas})


@caso(E2, "Crea una reserva válida (201, estado confirmada)")
def _():
    j = esperar(reservar(c1["id"], dia, 10, 1), 201)
    chequear(j.get("id") and j.get("estado") == "confirmada", f"falta id o estado incorrecto: {j}")
    estado["reserva_simple"] = j


@caso(E2, "Precio sin hora pico (precio_hora x horas)")
def _():
    chequear("reserva_simple" in estado, "no se creó la reserva")
    j = estado["reserva_simple"]
    chequear(iguales(j.get("precio_total"), c1["precio_hora"]), f"esperaba {c1['precio_hora']}, devolvió {j.get('precio_total')}")


@caso(E2, "Precio con hora pico (desde las 18, +25%)")
def _():
    j = esperar(reservar(c2["id"], dia, 20, 2), 201)
    esperado = c2["precio_hora"] * 1.25 * 2
    chequear(iguales(j.get("precio_total"), esperado), f"esperaba {esperado}, devolvió {j.get('precio_total')}")
    estado["reserva_pico"] = j


@caso(E2, "Precio mixto: 17 a 19 hs (1 hora normal + 1 pico)")
def _():
    j = esperar(reservar(c3["id"], dia, 17, 2), 201)
    esperado = c3["precio_hora"] + c3["precio_hora"] * 1.25
    chequear(iguales(j.get("precio_total"), esperado), f"esperaba {esperado}, devolvió {j.get('precio_total')}")


@caso(E2, "Queda guardada (GET /api/reservas/{id})")
def _():
    chequear("reserva_simple" in estado, "no se creó la reserva")
    j = esperar(llamar("GET", f"/api/reservas/{estado['reserva_simple']['id']}"), 200)
    chequear(j["hora_inicio"] == 10 and j["estado"] == "confirmada", f"datos incorrectos: {j}")


@caso(E2, "Horario superpuesto en la misma cancha -> 409")
def _():
    esperar(reservar(c2["id"], dia, 21, 1), 409)


@caso(E2, "Turno pegado (termina 22, arranca 22) se permite")
def _():
    esperar(reservar(c2["id"], dia, 22, 1), 201)


@caso(E2, "Mismo horario en otra cancha se permite")
def _():
    esperar(reservar(c1["id"], dia, 20, 2), 201)


@caso(E2, "Fecha pasada -> 400")
def _():
    esperar(reservar(c1["id"], date.today() - timedelta(days=2), 15, 1), 400)


@caso(E2, "Termina después de las 24 (23 hs x 2) -> 400")
def _():
    esperar(reservar(c1["id"], dia, 23, 2), 400)


@caso(E2, "Cliente inexistente -> 404")
def _():
    esperar(reservar(c1["id"], dia, 12, 1, cli=999999), 404)


@caso(E2, "Cancha inexistente -> 404")
def _():
    esperar(reservar(999999, dia, 12, 1), 404)


@caso(E2, "Validaciones del schema: hora fuera de 9 a 23, duración distinta de 1 o 2, fecha inválida -> 422")
def _():
    esperar(reservar(c1["id"], dia, 8, 1), 422)
    esperar(reservar(c1["id"], dia, 12, 3), 422)
    esperar(llamar("POST", "/api/reservas/", {"cancha_id": c1["id"], "cliente_id": cliente_id,
                                              "fecha": "no-es-fecha", "hora_inicio": 12, "duracion_horas": 1}), 422)


# ---------------------------------------------------------------------------
print("\n3) PATCH /api/reservas/{id}/cancelar")
E3 = "3. Cancelar reserva"

# Si el endpoint 2 no anda, se usa una reserva futura confirmada de los datos de ejemplo
# (así el endpoint 3 se puede corregir por separado).
if "reserva_simple" not in estado:
    _, todas = llamar("GET", "/api/reservas/")
    manana = (date.today() + timedelta(days=2)).isoformat()
    futuras = [r for r in todas or [] if r["estado"] == "confirmada" and r["fecha"] >= manana]
    if futuras:
        estado["reserva_simple"] = futuras[0]
        estado["respaldo"] = True
        print(f"  (el endpoint 2 no anda: se usa la reserva de ejemplo #{futuras[0]['id']})")


def turno_dentro_de_24hs():
    """Un horario libre que empiece en menos de 24 hs (para probar el reintegro del 50%)."""
    proximo = (datetime.now() + timedelta(hours=2)).replace(minute=0, second=0, microsecond=0)
    if proximo.hour < 9:
        proximo = proximo.replace(hour=9)
    return proximo.date(), proximo.hour


@caso(E3, "Cancela con 24 hs o más: reintegro del 100% (200)")
def _():
    chequear("reserva_simple" in estado, "no hay reserva para cancelar (ni del endpoint 2 ni de ejemplo)")
    r = estado["reserva_simple"]
    j = esperar(llamar("PATCH", f"/api/reservas/{r['id']}/cancelar"), 200)
    chequear(j.get("estado") == "cancelada", f"estado: {j.get('estado')}")
    chequear(iguales(j.get("reintegro"), r["precio_total"]), f"reintegro esperado {r['precio_total']}, devolvió {j.get('reintegro')}")


@caso(E3, "Queda cancelada en la base (GET /api/reservas/{id})")
def _():
    chequear("reserva_simple" in estado, "no hay reserva para cancelar (ni del endpoint 2 ni de ejemplo)")
    j = esperar(llamar("GET", f"/api/reservas/{estado['reserva_simple']['id']}"), 200)
    chequear(j["estado"] == "cancelada" and j.get("reintegro") is not None, f"estado {j['estado']}, reintegro {j.get('reintegro')}")


@caso(E3, "Cancelar dos veces -> 409")
def _():
    chequear("reserva_simple" in estado, "no hay reserva para cancelar (ni del endpoint 2 ni de ejemplo)")
    esperar(llamar("PATCH", f"/api/reservas/{estado['reserva_simple']['id']}/cancelar"), 409)


@caso(E3, "La cancelada libera el horario (se puede volver a reservar)")
def _():
    chequear("reserva_simple" in estado and "respaldo" not in estado, "necesita el endpoint 2")
    esperar(reservar(c1["id"], dia, 10, 1), 201)


@caso(E3, "Cancela con menos de 24 hs: reintegro del 50%")
def _():
    fecha, hora = turno_dentro_de_24hs()
    codigo, j = reservar(c3["id"], fecha, hora, 1)
    if codigo != 201:
        raise Falla(f"no se pudo crear la reserva de prueba para {fecha} {hora} hs (devolvió {codigo})")
    j2 = esperar(llamar("PATCH", f"/api/reservas/{j['id']}/cancelar"), 200)
    esperado = j["precio_total"] / 2
    chequear(iguales(j2.get("reintegro"), esperado), f"reintegro esperado {esperado}, devolvió {j2.get('reintegro')}")


@caso(E3, "Turno que ya se jugó -> 400")
def _():
    _, reservas = llamar("GET", "/api/reservas/")
    pasadas = [r for r in reservas or [] if r["estado"] == "confirmada" and r["fecha"] < date.today().isoformat()]
    chequear(pasadas, "no hay reservas pasadas confirmadas en la base (¿se borraron los datos de ejemplo?)")
    esperar(llamar("PATCH", f"/api/reservas/{pasadas[0]['id']}/cancelar"), 400)


@caso(E3, "Reserva inexistente -> 404")
def _():
    esperar(llamar("PATCH", "/api/reservas/999999/cancelar"), 404)


# ---------------------------------------------------------------------------
print("\nResumen")
totales = {}
for endpoint, ok in resultados:
    hechos, total = totales.get(endpoint, (0, 0))
    totales[endpoint] = (hechos + (1 if ok else 0), total + 1)
for endpoint, (hechos, total) in totales.items():
    print(f"  {endpoint:<26} {hechos}/{total}")
print(f"  {'TOTAL':<26} {sum(1 for _, ok in resultados if ok)}/{len(resultados)}\n")
