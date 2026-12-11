"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import Aviso from "@/components/Aviso";
import { api, Cancha, Cliente, mensajeDeError } from "@/lib/api";
import { formatoPesos } from "@/lib/formato";

const HORAS = Array.from({ length: 15 }, (_, i) => i + 9); // 9 a 23

export default function NuevaReservaPage() {
  const router = useRouter();
  const [canchas, setCanchas] = useState<Cancha[]>([]);
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  const [canchaId, setCanchaId] = useState("");
  const [clienteId, setClienteId] = useState("");
  const [fecha, setFecha] = useState("");
  const [horaInicio, setHoraInicio] = useState("20");
  const [duracion, setDuracion] = useState("1");

  useEffect(() => {
    Promise.all([api.canchas(), api.clientes()])
      .then(([cs, cls]) => {
        setCanchas(cs);
        setClientes(cls);
      })
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setEnviando(true);
    try {
      await api.crearReserva({
        cancha_id: Number(canchaId),
        cliente_id: Number(clienteId),
        fecha,
        hora_inicio: Number(horaInicio),
        duracion_horas: Number(duracion),
      });
      router.push("/");
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <>
      <h1>Nueva reserva</h1>
      {error && <Aviso tipo="error">{error}</Aviso>}

      <form className="panel" onSubmit={guardar}>
        <div className="campos">
          <label>
            Cancha
            <select value={canchaId} onChange={(e) => setCanchaId(e.target.value)} required>
              <option value="">Elegir…</option>
              {canchas.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre} ({c.tipo === "futbol5" ? "F5" : "F7"}, {formatoPesos(c.precio_hora)}/h)
                </option>
              ))}
            </select>
          </label>
          <label>
            Cliente
            <select value={clienteId} onChange={(e) => setClienteId(e.target.value)} required>
              <option value="">Elegir…</option>
              {clientes.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                </option>
              ))}
            </select>
          </label>
          <label>
            Fecha
            <input type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} required />
          </label>
          <label>
            Hora de inicio
            <select value={horaInicio} onChange={(e) => setHoraInicio(e.target.value)}>
              {HORAS.map((h) => (
                <option key={h} value={h}>
                  {h}:00
                </option>
              ))}
            </select>
          </label>
          <label>
            Duración
            <select value={duracion} onChange={(e) => setDuracion(e.target.value)}>
              <option value="1">1 hora</option>
              <option value="2">2 horas</option>
            </select>
          </label>
        </div>
        <div className="acciones">
          <button type="submit" disabled={enviando}>
            {enviando ? "Reservando…" : "Reservar"}
          </button>
          <button type="button" className="secundario" onClick={() => router.push("/")}>
            Volver
          </button>
        </div>
      </form>
    </>
  );
}
