import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api, money } from "../services/api";
interface Coupon {
  id?: number;
  code: string;
  kind: string;
  amount: string;
  active: boolean;
  rules: Record<string, unknown>;
}
export function CouponAdmin({ csrf }: { csrf: string }) {
  const [rows, setRows] = useState<Coupon[]>([]);
  const [editing, setEditing] = useState<Coupon>();
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    api<Coupon[]>("/admin/coupons")
      .then(setRows)
      .catch((e) => setError(e.message));
  }, [refresh]);
  async function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!editing) return;
    const form = new FormData(e.currentTarget);
    const rules: Record<string, unknown> = {};
    for (const k of [
      "expires",
      "minimum",
      "maximum",
      "usage_limit",
      "per_customer",
      "limit_items",
    ])
      rules[k] = form.get(k) || null;
    rules.minimum ||= "0";
    for (const k of ["individual_use", "exclude_sale"]) rules[k] = form.has(k);
    for (const k of [
      "product_ids",
      "exclude_product_ids",
      "category_ids",
      "exclude_category_ids",
    ])
      rules[k] = String(form.get(k) || "")
        .split(",")
        .map((v) => v.trim())
        .filter(Boolean)
        .map(Number);
    rules.emails = String(form.get("emails") || "")
      .split(",")
      .map((v) => v.trim())
      .filter(Boolean);
    setBusy(true);
    setError("");
    try {
      await api("/admin/coupons" + (editing.id ? "/" + editing.id : ""), {
        method: editing.id ? "PUT" : "POST",
        headers: { "X-CSRF-Token": csrf },
        body: JSON.stringify({
          code: form.get("code"),
          kind: form.get("kind"),
          amount: form.get("amount"),
          active: form.has("active"),
          rules,
        }),
      });
      setMessage("Cupom salvo.");
      setEditing(undefined);
      setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section>
      <h2>Cupons</h2>
      {error && <p role="alert">{error}</p>}
      {message && <p role="status">{message}</p>}
      <button
        className="button"
        onClick={() =>
          setEditing({
            code: "",
            kind: "percent",
            amount: "",
            active: true,
            rules: {},
          })
        }
      >
        Adicionar cupom
      </button>
      {editing && (
        <form className="oe-admin-editor" onSubmit={save}>
          <label>
            Código
            <input
              name="code"
              defaultValue={editing.code}
              readOnly={Boolean(editing.id)}
              required
              pattern="[A-Za-z0-9_-]+"
            />
          </label>
          <label>
            Tipo
            <select name="kind" defaultValue={editing.kind}>
              <option value="percent">Porcentagem</option>
              <option value="fixed_cart">Valor fixo no carrinho</option>
              <option value="fixed_product">Valor fixo por produto</option>
            </select>
          </label>
          <label>
            Valor
            <input
              name="amount"
              type="number"
              min="0"
              step="0.01"
              defaultValue={editing.amount}
              required
            />
          </label>
          <label>
            <input
              type="checkbox"
              name="active"
              defaultChecked={editing.active}
            />
            Ativo
          </label>
          {[
            ["expires", "Validade", "date"],
            ["minimum", "Valor mínimo do pedido", "number"],
            ["maximum", "Valor máximo do pedido", "number"],
            ["usage_limit", "Limite total de usos", "number"],
            ["per_customer", "Limite por cliente", "number"],
            ["limit_items", "Máximo de itens com desconto", "number"],
            [
              "product_ids",
              "IDs dos produtos permitidos (separados por vírgula)",
              "text",
            ],
            ["exclude_product_ids", "IDs dos produtos excluídos", "text"],
            ["category_ids", "IDs das categorias permitidas", "text"],
            ["exclude_category_ids", "IDs das categorias excluídas", "text"],
            [
              "emails",
              "E-mails permitidos (separados por vírgula; aceita *)",
              "text",
            ],
          ].map(([name, label, type]) => (
            <label key={name}>
              {label}
              <input
                type={type}
                name={name}
                defaultValue={
                  Array.isArray(editing.rules[name])
                    ? (editing.rules[name] as unknown[]).join(",")
                    : String(editing.rules[name] ?? "")
                }
                step={
                  ["minimum", "maximum"].includes(name) ? "0.01" : undefined
                }
              />
            </label>
          ))}
          <label>
            <input
              type="checkbox"
              name="individual_use"
              defaultChecked={Boolean(editing.rules.individual_use)}
            />
            Não combinar com outros cupons
          </label>
          <label>
            <input
              type="checkbox"
              name="exclude_sale"
              defaultChecked={Boolean(editing.rules.exclude_sale)}
            />
            Excluir produtos em promoção
          </label>
          <div className="oe-admin-actions">
            <button className="button" disabled={busy}>
              Salvar
            </button>
            <button
              className="button button--ghost"
              type="button"
              onClick={() => setEditing(undefined)}
            >
              Cancelar
            </button>
          </div>
        </form>
      )}
      <table className="oe-admin-table">
        <thead>
          <tr>
            <th>Código</th>
            <th>Desconto</th>
            <th>Ativo</th>
            <th>Ações</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              <td>{row.code}</td>
              <td>
                {row.kind === "percent" ? row.amount + "%" : money(row.amount)}
              </td>
              <td>{row.active ? "Sim" : "Não"}</td>
              <td>
                <button
                  className="button button--ghost"
                  onClick={() => setEditing(row)}
                >
                  Editar
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
