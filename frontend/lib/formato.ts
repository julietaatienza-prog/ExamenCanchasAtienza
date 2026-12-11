const pesos = new Intl.NumberFormat("es-AR", { style: "currency", currency: "ARS" });

export function formatoPesos(valor: number): string {
  return pesos.format(valor);
}

/** "2026-12-20" -> "20/12/2026" */
export function formatoFecha(valor: string): string {
  const [anio, mes, dia] = valor.slice(0, 10).split("-");
  return `${dia}/${mes}/${anio}`;
}

export function formatoFechaHora(valor: string): string {
  return new Date(valor).toLocaleString("es-AR", { dateStyle: "short", timeStyle: "short" });
}

/** 17, 2 -> "17 a 19 hs" */
export function formatoTurno(horaInicio: number, horas: number): string {
  return `${horaInicio} a ${horaInicio + horas} hs`;
}
