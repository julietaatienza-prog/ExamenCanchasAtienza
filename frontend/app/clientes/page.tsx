"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import Aviso from "@/components/Aviso";
import { api, Cliente, mensajeDeError } from "@/lib/api";
import { formatoFechaHora } from "@/lib/formato";

const VACIO = { nombre: "", email: "", telefono: "" };

export default function ClientesPage() {
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [form, setForm] = useState(VACIO);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  const cargar = useCallback(async () => {
    try {
      setClientes(await api.clientes());
    } catch (e) {
      setError(mensajeDeError(e));
    }
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  function cambiar(campo: keyof typeof VACIO, valor: string) {
    setForm((f) => ({ ...f, [campo]: valor }));
  }

  async function guardar(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setOk(null);
    setEnviando(true);
    try {
      const creado = await api.crearCliente(form);
      setOk(`Cliente "${creado.nombre}" creado con id ${creado.id}.`);
      setForm(VACIO);
      await cargar();
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <>
      <h1>Clientes</h1>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {ok && <Aviso tipo="ok">{ok}</Aviso>}

      <form className="panel" onSubmit={guardar}>
        <div className="campos">
          <label>
            Nombre
            <input value={form.nombre} onChange={(e) => cambiar("nombre", e.target.value)} />
          </label>
          <label>
            Email
            <input value={form.email} onChange={(e) => cambiar("email", e.target.value)} />
          </label>
          <label>
            Teléfono
            <input value={form.telefono} onChange={(e) => cambiar("telefono", e.target.value)} />
          </label>
        </div>
        <div className="acciones">
          <button type="submit" disabled={enviando}>
            {enviando ? "Guardando…" : "Agregar cliente"}
          </button>
        </div>
      </form>

      <h2>Listado</h2>
      <div className="tabla-contenedor">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Nombre</th>
              <th>Email</th>
              <th>Teléfono</th>
              <th>Registro</th>
            </tr>
          </thead>
          <tbody>
            {clientes.map((c) => (
              <tr key={c.id}>
                <td>{c.id}</td>
                <td>{c.nombre}</td>
                <td>{c.email}</td>
                <td>{c.telefono}</td>
                <td>{formatoFechaHora(c.fecha_registro)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {clientes.length === 0 && <p className="vacio">No hay clientes.</p>}
      </div>
    </>
  );
}
