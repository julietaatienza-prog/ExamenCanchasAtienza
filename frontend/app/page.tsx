"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import Aviso from "@/components/Aviso";
import { api, mensajeDeError, Reserva } from "@/lib/api";
import { formatoFecha, formatoPesos, formatoTurno } from "@/lib/formato";

export default function ReservasPage() {
  const [reservas, setReservas] = useState<Reserva[]>([]);
  const [fecha, setFecha] = useState("");
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);

  const cargar = useCallback(async () => {
    setCargando(true);
    try {
      setReservas(await api.reservas(fecha || undefined));
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setCargando(false);
    }
  }, [fecha]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  async function cancelar(reserva: Reserva) {
    setError(null);
    setOk(null);
    try {
      const cancelada = await api.cancelarReserva(reserva.id);
      setOk(`Reserva #${cancelada.id} cancelada. Reintegro: ${formatoPesos(cancelada.reintegro ?? 0)}.`);
      await cargar();
    } catch (e) {
      setError(mensajeDeError(e));
    }
  }

  return (
    <>
      <div className="encabezado">
        <h1>Reservas</h1>
        <div className="filtros">
          <input type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} aria-label="Filtrar por fecha" />
          {fecha && (
            <button className="secundario" onClick={() => setFecha("")}>
              Ver todas
            </button>
          )}
          <Link className="boton" href="/reservas/nueva">
            Nueva reserva
          </Link>
        </div>
      </div>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {ok && <Aviso tipo="ok">{ok}</Aviso>}

      <div className="tabla-contenedor">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Fecha</th>
              <th>Turno</th>
              <th>Cancha</th>
              <th>Cliente</th>
              <th className="numero">Precio</th>
              <th>Estado</th>
              <th className="numero">Reintegro</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {reservas.map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td>{formatoFecha(r.fecha)}</td>
                <td>{formatoTurno(r.hora_inicio, r.duracion_horas)}</td>
                <td>{r.cancha}</td>
                <td>{r.cliente}</td>
                <td className="numero">{formatoPesos(r.precio_total)}</td>
                <td>
                  <span className={`estado estado-${r.estado}`}>{r.estado}</span>
                </td>
                <td className="numero">{r.reintegro == null ? "-" : formatoPesos(r.reintegro)}</td>
                <td>
                  {r.estado === "confirmada" && (
                    <button className="peligro chico" onClick={() => cancelar(r)}>
                      Cancelar
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!cargando && reservas.length === 0 && <p className="vacio">No hay reservas.</p>}
        {cargando && <p className="vacio">Cargando…</p>}
      </div>
    </>
  );
}
