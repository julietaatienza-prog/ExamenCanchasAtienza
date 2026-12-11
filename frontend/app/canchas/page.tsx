"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import Aviso from "@/components/Aviso";
import { api, Cancha, mensajeDeError } from "@/lib/api";
import { formatoPesos } from "@/lib/formato";

export default function CanchasPage() {
  const [canchas, setCanchas] = useState<Cancha[]>([]);
  const [nombre, setNombre] = useState("");
  const [tipo, setTipo] = useState<Cancha["tipo"]>("futbol5");
  const [precioHora, setPrecioHora] = useState("");
  const [techada, setTechada] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);

  const cargar = useCallback(async () => {
    try {
      setCanchas(await api.canchas());
    } catch (e) {
      setError(mensajeDeError(e));
    }
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setOk(null);
    try {
      const creada = await api.crearCancha({ nombre, tipo, precio_hora: Number(precioHora), techada });
      setOk(`Cancha "${creada.nombre}" creada.`);
      setNombre("");
      setPrecioHora("");
      setTechada(false);
      await cargar();
    } catch (e) {
      setError(mensajeDeError(e));
    }
  }

  return (
    <>
      <h1>Canchas</h1>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {ok && <Aviso tipo="ok">{ok}</Aviso>}

      <form className="panel" onSubmit={guardar}>
        <div className="campos">
          <label>
            Nombre
            <input value={nombre} onChange={(e) => setNombre(e.target.value)} />
          </label>
          <label>
            Tipo
            <select value={tipo} onChange={(e) => setTipo(e.target.value as Cancha["tipo"])}>
              <option value="futbol5">Fútbol 5</option>
              <option value="futbol7">Fútbol 7</option>
            </select>
          </label>
          <label>
            Precio por hora
            <input type="number" value={precioHora} onChange={(e) => setPrecioHora(e.target.value)} />
          </label>
          <label className="check">
            <input type="checkbox" checked={techada} onChange={(e) => setTechada(e.target.checked)} />
            Techada
          </label>
        </div>
        <div className="acciones">
          <button type="submit">Agregar cancha</button>
        </div>
      </form>

      <h2>Listado</h2>
      <div className="tabla-contenedor">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Nombre</th>
              <th>Tipo</th>
              <th className="numero">Precio por hora</th>
              <th>Techada</th>
            </tr>
          </thead>
          <tbody>
            {canchas.map((c) => (
              <tr key={c.id}>
                <td>{c.id}</td>
                <td>{c.nombre}</td>
                <td>{c.tipo === "futbol5" ? "Fútbol 5" : "Fútbol 7"}</td>
                <td className="numero">{formatoPesos(c.precio_hora)}</td>
                <td>{c.techada ? "Sí" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
