type Props = {
  tipo: "error" | "ok";
  children: React.ReactNode;
};

export default function Aviso({ tipo, children }: Props) {
  return <p className={`aviso aviso-${tipo}`}>{children}</p>;
}
