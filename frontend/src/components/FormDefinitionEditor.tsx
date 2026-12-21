import type { NativeContract, NativeField } from "./NativeForm";
type Definition = NativeContract["definition"];
function Fields({
  fields,
  onChange,
}: {
  fields: NativeField[];
  onChange: (value: NativeField[]) => void;
}) {
  const edit = (index: number, patch: Partial<NativeField>) =>
    onChange(fields.map((f, i) => (i === index ? { ...f, ...patch } : f)));
  return (
    <div>
      {fields.map((f, index) => (
        <fieldset key={index}>
          <legend>
            {f.type === "columns"
              ? "Colunas"
              : f.type === "submit"
                ? "Botão de envio"
                : f.label || f.name}
          </legend>
          {f.type === "columns" ? (
            f.columns?.map((column, col) => (
              <Fields
                key={col}
                fields={column}
                onChange={(value) =>
                  edit(index, {
                    columns: f.columns?.map((v, j) => (j === col ? value : v)),
                  })
                }
              />
            ))
          ) : (
            <>
              <label>
                Rótulo
                <input
                  value={f.label || ""}
                  onChange={(e) => edit(index, { label: e.target.value })}
                />
              </label>
              {f.type !== "submit" && (
                <>
                  <label>
                    Identificação do campo
                    <input
                      required
                      pattern="[a-zA-Z0-9_.-]+"
                      value={f.name}
                      onChange={(e) => edit(index, { name: e.target.value })}
                    />
                  </label>
                  <label>
                    Tipo
                    <select
                      value={f.type}
                      onChange={(e) => edit(index, { type: e.target.value })}
                    >
                      <option value="text">Texto</option>
                      <option value="email">E-mail</option>
                      <option value="textarea">Texto longo</option>
                      <option value="select">Lista de opções</option>
                    </select>
                  </label>
                  <label>
                    Texto de exemplo
                    <input
                      value={f.placeholder || ""}
                      onChange={(e) =>
                        edit(index, { placeholder: e.target.value })
                      }
                    />
                  </label>
                  <label>
                    <input
                      type="checkbox"
                      checked={f.required || false}
                      onChange={(e) =>
                        edit(index, { required: e.target.checked })
                      }
                    />
                    Obrigatório
                  </label>
                  <label>
                    Máximo de caracteres
                    <input
                      type="number"
                      min={1}
                      max={10000}
                      value={f.max_length || 500}
                      onChange={(e) =>
                        edit(index, { max_length: Number(e.target.value) })
                      }
                    />
                  </label>
                  <label>
                    Máscara (9 representa um dígito)
                    <input
                      value={f.mask || ""}
                      onChange={(e) => edit(index, { mask: e.target.value })}
                    />
                  </label>
                  {f.type === "select" && (
                    <div>
                      {(f.options || []).map((o, j) => (
                        <div key={j}>
                          <label>
                            Opção
                            <input
                              required
                              value={o.label}
                              onChange={(e) =>
                                edit(index, {
                                  options: f.options?.map((v, k) =>
                                    k === j
                                      ? { ...v, label: e.target.value }
                                      : v,
                                  ),
                                })
                              }
                            />
                          </label>
                          <label>
                            Valor registrado
                            <input
                              required
                              value={o.value}
                              onChange={(e) =>
                                edit(index, {
                                  options: f.options?.map((v, k) =>
                                    k === j
                                      ? { ...v, value: e.target.value }
                                      : v,
                                  ),
                                })
                              }
                            />
                          </label>
                          <button
                            type="button"
                            onClick={() =>
                              edit(index, {
                                options: f.options?.filter((_, k) => k !== j),
                              })
                            }
                          >
                            Remover opção
                          </button>
                        </div>
                      ))}
                      <button
                        type="button"
                        onClick={() =>
                          edit(index, {
                            options: [
                              ...(f.options || []),
                              {
                                label: "Nova opção",
                                value:
                                  "opcao-" + crypto.randomUUID().slice(0, 8),
                              },
                            ],
                          })
                        }
                      >
                        Adicionar opção
                      </button>
                    </div>
                  )}
                </>
              )}
            </>
          )}
          <button
            type="button"
            disabled={index === 0}
            onClick={() => {
              const next = [...fields];
              [next[index - 1], next[index]] = [next[index], next[index - 1]];
              onChange(next);
            }}
          >
            Subir
          </button>
          <button
            type="button"
            onClick={() => onChange(fields.filter((_, i) => i !== index))}
          >
            Retirar campo
          </button>
        </fieldset>
      ))}
      <button
        type="button"
        className="button button--ghost"
        onClick={() =>
          onChange([
            ...fields,
            {
              type: "text",
              name: "campo_" + crypto.randomUUID().slice(0, 8),
              label: "Novo campo",
              required: false,
              max_length: 500,
            },
          ])
        }
      >
        Adicionar campo
      </button>
    </div>
  );
}
export function FormDefinitionEditor({
  value,
  onChange,
}: {
  value: Definition;
  onChange: (value: Definition) => void;
}) {
  return (
    <details>
      <summary>Editar campos e confirmação</summary>
      <Fields
        fields={value.fields}
        onChange={(fields) => onChange({ ...value, fields })}
      />
      <label>
        Texto do botão
        <input
          required
          value={value.submit_label}
          onChange={(e) => onChange({ ...value, submit_label: e.target.value })}
        />
      </label>
      <label>
        Mensagem após o envio
        <textarea
          required
          value={value.confirmation}
          onChange={(e) => onChange({ ...value, confirmation: e.target.value })}
        />
      </label>
      <label>
        <input
          type="checkbox"
          checked={value.hide_form}
          onChange={(e) => onChange({ ...value, hide_form: e.target.checked })}
        />
        Ocultar formulário após o envio
      </label>
    </details>
  );
}
