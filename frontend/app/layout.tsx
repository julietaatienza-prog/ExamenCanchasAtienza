import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Canchas - Examen",
  description: "Reservas de canchas de fútbol",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <header className="barra">
          <div className="contenedor barra-interior">
            <span className="marca">Canchas</span>
            <nav>
              <Link href="/">Reservas</Link>
              <Link href="/reservas/nueva">Nueva reserva</Link>
              <Link href="/clientes">Clientes</Link>
              <Link href="/canchas">Canchas</Link>
            </nav>
          </div>
        </header>
        <main className="contenedor">{children}</main>
      </body>
    </html>
  );
}
