import { useEffect, useRef, useState } from "react";
import { api } from "../services/api";
export function IntegrationAdmin({ csrf }: { csrf: string }) {
  const [config, setConfig] = useState<Record<string, boolean>>();
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const request = useRef("");
  useEffect(() => {
    api<Record<string, boolean>>("/admin/integrations")
      .then(setConfig)
      .catch((e) => setError(e.message));
  }, []);
  return (
    <section>
      <h2>Integrações</h2>
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
      {config && (
        <>
          <dl>
            {Object.entries({
              enabled: "Integrações habilitadas",
              payment_configured: "Mercado Pago configurado",
              payment_sandbox: "Mercado Pago em ambiente de teste",
              escola_configured: "Escola Avançada configurada",
              smtp_configured: "E-mail configurado",
            }).map(([key, label]) => (
              <div key={key}>
                <dt>{label}</dt>
                <dd>{config[key] ? "Sim" : "Não"}</dd>
              </div>
            ))}
          </dl>
          <p>
            A sincronização importa e atualiza os produtos da API, preservando
            as URLs dos produtos correspondentes. A substituição do catálogo é
            executada somente pelo script de manutenção, com backup e
            confirmação. Acompanhe o resultado em “Envios e matrículas”.
          </p>
          <button
            className="button"
            disabled={busy || !config.enabled || !config.escola_configured}
            onClick={async () => {
              setBusy(true);
              setError("");
              request.current ||= crypto.randomUUID();
              try {
                const result = await api<{ job_id: number; status: string }>(
                  "/admin/integrations/escola/sync",
                  {
                    method: "POST",
                    headers: { "X-CSRF-Token": csrf },
                    body: JSON.stringify({ request_id: request.current }),
                  },
                );
                setMessage("Sincronização #" + result.job_id + " na fila.");
                request.current = "";
              } catch (e) {
                setError((e as Error).message);
              } finally {
                setBusy(false);
              }
            }}
          >
            Sincronizar produtos
          </button>
        </>
      )}
    </section>
  );
}
export function OrderActions({
  id,
  csrf,
  onChange,
}: {
  id: number;
  csrf: string;
  onChange: () => void;
}) {
  const [action, setAction] = useState("");
  const [amount, setAmount] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const request = useRef("");
  async function run(kind: string) {
    setBusy(true);
    setError("");
    request.current ||= crypto.randomUUID();
    try {
      await api("/admin/orders/" + id + "/action", {
        method: "POST",
        headers: { "X-CSRF-Token": csrf },
        body: JSON.stringify({
          action: kind,
          amount: kind === "refund" && amount ? amount : null,
          request_id: request.current,
        }),
      });
      setAction("");
      request.current = "";
      onChange();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div>
      {error && <p role="alert">{error}</p>}
      <div className="oe-admin-actions">
        <button
          className="oe-text-button"
          disabled={busy}
          onClick={() => run("refresh")}
        >
          Consultar pagamento
        </button>
        <button
          className="oe-text-button"
          disabled={busy}
          onClick={() => {
            setAction("cancel");
            request.current = "";
          }}
        >
          Cancelar pagamento
        </button>
        <button
          className="oe-text-button"
          disabled={busy}
          onClick={() => {
            setAction("refund");
            request.current = "";
          }}
        >
          Reembolsar
        </button>
      </div>
      {action && (
        <div>
          <p>
            {action === "cancel"
              ? "Confirmar cancelamento do pagamento pendente?"
              : "Confirmar devolução ao pagador? Deixe o valor vazio para reembolso integral."}
          </p>
          {action === "refund" && (
            <label>
              Valor do reembolso
              <input
                type="number"
                min="0.01"
                step="0.01"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
              />
            </label>
          )}
          <button
            className="button"
            disabled={busy}
            onClick={() => run(action)}
          >
            Confirmar {action === "cancel" ? "cancelamento" : "reembolso"}
          </button>
          <button
            className="oe-text-button"
            disabled={busy}
            onClick={() => setAction("")}
          >
            Voltar
          </button>
        </div>
      )}
    </div>
  );
}
