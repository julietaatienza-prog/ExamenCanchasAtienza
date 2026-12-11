# Examen final — Diciembre 2026: Reservas de canchas

Un complejo de fútbol 5 quiere un sistema para que sus **clientes** reserven **canchas** por hora.

El proyecto ya está armado con la misma estructura que vienen usando (`InitialStructure`):
backend en FastAPI + SQLAlchemy + PostgreSQL y frontend en Next.js, ya conectados.
**Faltan tres endpoints.** El frontend ya los llama: cuando los terminen, las pantallas van a andar solas.

## Cómo levantarlo

Necesitan **Python 3.10 a 3.14**, **Node.js 20+** y **PostgreSQL** (el mismo que usan con pgAdmin).
**No hace falta internet**: los paquetes del backend y del frontend vienen dentro de la carpeta.

1. **Copiar la carpeta `ExamenCanchas` del pendrive al Escritorio** y trabajar ahí (no desde el pendrive).
2. Si su usuario/contraseña de PostgreSQL no es `postgres` / `postgres`: copiar `backend/.env.example`
   como `backend/.env` y cambiar la contraseña en `DATABASE_URL`.
3. Doble clic en **`iniciar.bat`**. La primera vez tarda unos minutos: crea el `venv`, instala los
   paquetes y descomprime los del frontend.

| Qué | Dónde |
|---|---|
| Frontend | http://localhost:3000 |
| Backend (Swagger) | http://localhost:8000/docs |

El backend se reinicia solo cuando guardan un archivo (`--reload`). Si se rompe algo, el error aparece
en la ventana **"Backend - Examen"**.

### Base de datos

La base `examen_canchas` se crea sola al levantar el backend, con las tablas y algunos datos de ejemplo.
La pueden ver en **pgAdmin** (refrescar la lista de bases si no aparece). Las tablas están en
`backend/src/db/tables.sql`.

```
canchas 1 ──── N reservas N ──── 1 clientes
```

## Lo que ya está hecho

| Endpoint | |
|---|---|
| `GET /api/canchas/` | Lista las canchas |
| `POST /api/canchas/` | **Ejemplo completo** en todas las capas: úsenlo de guía |
| `GET /api/clientes/`, `GET /api/clientes/{id}` | |
| `GET /api/reservas/` (`?fecha=` y `?cancha_id=`), `GET /api/reservas/{id}` | |

Los **models** están todos hechos (son las tablas de `tables.sql`). También están los DTOs de respuesta
`ClienteResponseDTO` y `ReservaResponseDTO` con sus mappers, porque los usan los GET.

Los errores se lanzan en el **service** con las excepciones de `src/utils/errors.py`, y el middleware
los convierte en la respuesta HTTP:

| Excepción | Respuesta |
|---|---|
| `BadRequestError` | 400 |
| `NotFoundError` | 404 |
| `ConflictError` | 409 |
| (los schemas, solos) | 422 |

## Lo que tienen que hacer

Cada endpoint es **una funcionalidad completa, de punta a punta**: schema, DTO, mapper, repository,
service y router. Busquen `ENDPOINT 1`, `ENDPOINT 2` y `ENDPOINT 3` (y `TODO`) en `backend/src`.
Mientras no estén hechos, responden **501** ("Este endpoint todavía no está implementado").

```
schema (valida, 422) -> router -> DTO -> service (reglas, 400/404/409) -> repository (BD) -> model
                                                  service <- model ; mapper: model -> DTO de respuesta
```

---

### Endpoint 1 — Alta de cliente (HU1)

> **Como** recepcionista, **quiero** registrar un cliente nuevo, **para** poder tomarle reservas.

`POST /api/clientes/` — pantalla **Clientes**

```json
{ "nombre": "Lucía Fernández", "email": "lucia@example.com", "telefono": "11 4444-0000" }
```

| Capa | Archivo | Qué hay que hacer |
|---|---|---|
| Schema | `schemas/cliente_schema.py` | `CreateClienteSchema` con sus validaciones |
| DTO | `dtos/cliente_dto.py` | `CreateClienteDTO` (la respuesta ya está: `ClienteResponseDTO`) |
| Repository | `repositories/cliente_repository.py` | `find_by_email`, `create` |
| Service | `services/cliente_service.py` | `create` |
| Router | `routers/cliente_router.py` | `create_cliente` |

- [ ] El schema valida (422): `nombre` de 2 a 100 caracteres, `email` válido y `telefono` de 6 a 30 caracteres;
      los tres obligatorios.
- [ ] El email se guarda en **minúsculas** y sin espacios al principio ni al final.
- [ ] El email es **único**. Si ya existe un cliente con ese email (sin importar mayúsculas) → **409**.
- [ ] `fecha_registro` se guarda automáticamente.
- [ ] Responde **201** con el cliente creado.

---

### Endpoint 2 — Crear reserva (HU2)

> **Como** cliente, **quiero** reservar una cancha en un día y horario, **para** jugar con mis amigos.

`POST /api/reservas/` — pantalla **Nueva reserva**

```json
{ "cancha_id": 2, "cliente_id": 1, "fecha": "2026-12-20", "hora_inicio": 17, "duracion_horas": 2 }
```

| Capa | Archivo | Qué hay que hacer |
|---|---|---|
| Schema | `schemas/reserva_schema.py` | `CreateReservaSchema` con sus validaciones |
| DTO | `dtos/reserva_dto.py` | `CreateReservaDTO` (la respuesta ya está: `ReservaResponseDTO`) |
| Repository | `repositories/reserva_repository.py` | `list_confirmadas`, `create` |
| Service | `services/reserva_service.py` | `create` (y el cálculo del precio) |
| Router | `routers/reserva_router.py` | `create_reserva` |

- [ ] El schema valida (422): `fecha` tiene que ser una fecha, `hora_inicio` de 9 a 23 y `duracion_horas` 1 o 2.
- [ ] La `fecha` no puede ser anterior a hoy → **400**.
- [ ] El turno no puede terminar después de las 24 (por ejemplo 23 hs con 2 horas) → **400**.
- [ ] Si el cliente no existe → **404**. Si la cancha no existe → **404**.
- [ ] La cancha no puede tener otra reserva **confirmada** que se superponga ese mismo día → **409**.
      Las canceladas no cuentan. Un turno que termina a las 20 y otro que empieza a las 20 **no** se superponen.
- [ ] El precio se calcula **hora por hora**: cada hora cuesta el `precio_hora` de la cancha, y las horas
      que arrancan **a las 18 o más tarde** cuestan un **25% más**.
      Ejemplo: Cancha 2 ($18.000/h), de 17 a 19 hs → 18.000 + 22.500 = **$40.500**.
- [ ] La reserva se crea con estado `confirmada`.
- [ ] Responde **201** con la reserva creada.

---

### Endpoint 3 — Cancelar reserva (HU3)

> **Como** cliente, **quiero** cancelar una reserva, **para** liberar la cancha y recuperar mi plata.

`PATCH /api/reservas/{id}/cancelar` (sin body) — botón **Cancelar** en la pantalla **Reservas**

| Capa | Archivo | Qué hay que hacer |
|---|---|---|
| DTO | `dtos/reserva_dto.py` | agregar el campo `reintegro` en `ReservaResponseDTO` |
| Mapper | `mappers/reserva_mapper.py` | completar `reintegro` en `to_reserva_response` |
| Repository | `repositories/reserva_repository.py` | `update` |
| Service | `services/reserva_service.py` | `cancelar` |
| Router | `routers/reserva_router.py` | `cancelar_reserva` |

> Cuando agreguen `reintegro` al DTO, todas las reservas (también en los GET) lo van a mostrar.

- [ ] Si la reserva no existe → **404**.
- [ ] Si ya estaba cancelada → **409**.
- [ ] Si el turno ya empezó o ya se jugó (fecha + hora de inicio ya pasaron) → **400**.
- [ ] Se calcula el `reintegro`:
  - si faltan **24 horas o más** para el turno → el **100%** del `precio_total`;
  - si faltan **menos de 24 horas** → el **50%**.
- [ ] La reserva pasa a estado `cancelada` y se guarda el reintegro.
- [ ] Responde **200** con la reserva actualizada; en `reintegro` aparece lo que se devuelve
      (`null` en las reservas que no se cancelaron).

---

## Cómo comprobar que anda

- Desde el **frontend**: dar de alta un cliente, reservarle una cancha y cancelarla.
- Desde **Swagger** (`/docs`): probar los casos de error.
- Desde **pgAdmin**: verificar con una consulta que los datos quedaron bien guardados.

## Reglas de la arquitectura (las mismas de siempre)

1. `routers` no tocan la BD.
2. `services` no tocan `Request` / `Response`: lanzan excepciones.
3. `repositories` no tienen lógica de negocio.
4. `models` no salen del repository / service.
5. `schemas` solo en routers.
6. Al cliente siempre va un DTO, nunca un Model.

## Qué se evalúa

- Que los tres endpoints cumplan los criterios y devuelvan los códigos HTTP pedidos.
- Que se respeten las capas (router → service → repository) y las reglas de la arquitectura.
- Que el código sea claro.
