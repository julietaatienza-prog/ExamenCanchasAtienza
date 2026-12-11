// Cliente HTTP del backend. Todas las llamadas a la API pasan por acá.

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Cancha = {
  id: number;
  nombre: string;
  tipo: "futbol5" | "futbol7";
  precio_hora: number;
  techada: boolean;
};

export type Cliente = {
  id: number;
  nombre: string;
  email: string;
  telefono: string;
  fecha_registro: string;
};

export type Reserva = {
  id: number;
  cancha_id: number;
  cancha: string;
  cliente_id: number;
  cliente: string;
  fecha: string;
  hora_inicio: number;
  duracion_horas: number;
  precio_total: number;
  estado: "confirmada" | "cancelada";
  reintegro?: number | null;   // lo agregan en el Endpoint 3
  creada_en: string;
};

export type CrearCancha = Omit<Cancha, "id">;
export type CrearCliente = Pick<Cliente, "nombre" | "email" | "telefono">;
export type CrearReserva = Pick<Reserva, "cancha_id" | "cliente_id" | "fecha" | "hora_inicio" | "duracion_horas">;

/** Error devuelto por la API. `status` es el código HTTP (400, 404, 409, 422, 501...). */
export class ApiError extends Error {
  constructor(public status: number, mensaje: string) {
    super(mensaje);
  }
}

type ErrorFastApi = {
  message?: string;
  detail?: string | { loc?: (string | number)[]; msg: string }[];
};

function mensajeDeLaApi(status: number, metodo: string, ruta: string, datos: ErrorFastApi | null): string {
  // Errores propios del backend (AppError): { error, message }
  if (datos?.message) return datos.message;

  // Errores de validación de Pydantic (422): { detail: [{ loc, msg }] }
  if (Array.isArray(datos?.detail)) {
    return datos.detail
      .map((d) => `${d.loc?.filter((x) => x !== "body").join(".") ?? ""}: ${d.msg}`)
      .join(" · ");
  }

  // La ruta no existe (404 "Not Found") o no acepta ese método (405)
  if (status === 404 || status === 405) {
    return `El backend no tiene ${metodo} ${ruta.split("?")[0]} (¿falta implementar el endpoint?).`;
  }

  return typeof datos?.detail === "string" ? datos.detail : `Error ${status}`;
}

async function pedir<T>(metodo: string, ruta: string, body?: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${ruta}`, {
      method: metodo,
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, `No se pudo conectar con el backend (${API_URL}). ¿Está levantado?`);
  }

  const texto = await res.text();
  let datos: unknown = null;
  try {
    datos = texto ? JSON.parse(texto) : null;
  } catch {
    datos = null;
  }

  if (!res.ok) {
    throw new ApiError(res.status, mensajeDeLaApi(res.status, metodo, ruta, datos as ErrorFastApi | null));
  }
  return datos as T;
}

export const api = {
  canchas: () => pedir<Cancha[]>("GET", "/api/canchas/"),
  crearCancha: (datos: CrearCancha) => pedir<Cancha>("POST", "/api/canchas/", datos),

  clientes: () => pedir<Cliente[]>("GET", "/api/clientes/"),
  crearCliente: (datos: CrearCliente) => pedir<Cliente>("POST", "/api/clientes/", datos),

  reservas: (fecha?: string) =>
    pedir<Reserva[]>("GET", `/api/reservas/${fecha ? `?fecha=${encodeURIComponent(fecha)}` : ""}`),
  crearReserva: (datos: CrearReserva) => pedir<Reserva>("POST", "/api/reservas/", datos),
  cancelarReserva: (id: number) => pedir<Reserva>("PATCH", `/api/reservas/${id}/cancelar`),
};

export function mensajeDeError(e: unknown): string {
  return e instanceof Error ? e.message : "Error inesperado";
}
