import { useRef, useState } from "react";
import { api } from "../services/api";
export function JobResolution({
  id,
  csrf,
  onChange,
}: {
  id: number;
  csrf: string;
  onChange: () => void;
}) {
  const [open, setOpen] = useState(false),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const request = useRef("");
  return (
    <div>
      {error && <p role="alert">{error}</p>}
      <button className="oe-text-button" onClick={() => setOpen(!open)}>
        Revisar operação
      </button>
      {open && (
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            const data = Object.fromEntries(new FormData(e.currentTarget));
            setBusy(true);
            setError("");
            request.current ||= crypto.randomUUID();
            try {
              await api(`/admin/jobs/${id}/resolve`, {
                method: "POST",
                headers: { "X-CSRF-Token": csrf },
                body: JSON.stringify({ ...data, request_id: request.current }),
              });
              onChange();
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          <p>
            Confira primeiro o resultado no provedor. Uma repetição sem essa
            conferência pode duplicar matrícula ou mensagem.
          </p>
          <label>
            Resultado confirmado
            <select
              name="action"
              required
              onChange={() => {
                request.current = "";
              }}
            >
              <option value="">Selecione</option>
              <option value="confirmed_sent">
                Operação concluída no provedor
              </option>
              <option value="retry_confirmed_absent">
                Nenhum efeito ocorreu; liberar nova tentativa
              </option>
            </select>
          </label>
          <label>
            Referência e evidência da conferência
            <textarea
              name="evidence"
              required
              minLength={20}
              maxLength={2000}
              onChange={() => {
                request.current = "";
              }}
            />
          </label>
          <button className="button" disabled={busy}>
            Registrar conferência
          </button>
        </form>
      )}
    </div>
  );
}
