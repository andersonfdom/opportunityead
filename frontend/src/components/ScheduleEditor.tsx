import { useState } from "react";
export type DaySchedule = {
  enabled: boolean;
  slots: { start: string; end: string }[];
};
export type Schedule = {
  weekly: Record<string, DaySchedule>;
  overrides: Record<string, DaySchedule>;
};
function Day({
  label,
  value,
  onChange,
}: {
  label: string;
  value: DaySchedule;
  onChange: (value: DaySchedule) => void;
}) {
  return (
    <fieldset>
      <legend>{label}</legend>
      <label>
        <input
          type="checkbox"
          checked={value.enabled}
          onChange={(e) => onChange({ ...value, enabled: e.target.checked })}
        />
        Disponível
      </label>
      {value.enabled && (
        <>
          {value.slots.map((slot, i) => (
            <div key={i}>
              <label>
                Início
                <input
                  type="time"
                  value={slot.start}
                  required
                  onChange={(e) =>
                    onChange({
                      ...value,
                      slots: value.slots.map((s, j) =>
                        i === j ? { ...s, start: e.target.value } : s,
                      ),
                    })
                  }
                />
              </label>
              <label>
                Fim
                <input
                  type="time"
                  value={slot.end}
                  required
                  onChange={(e) =>
                    onChange({
                      ...value,
                      slots: value.slots.map((s, j) =>
                        i === j ? { ...s, end: e.target.value } : s,
                      ),
                    })
                  }
                />
              </label>
              <button
                type="button"
                onClick={() =>
                  onChange({
                    ...value,
                    slots: value.slots.filter((_, j) => i !== j),
                  })
                }
              >
                Remover intervalo
              </button>
            </div>
          ))}
          <button
            type="button"
            onClick={() =>
              onChange({
                ...value,
                slots: [...value.slots, { start: "09:00", end: "17:00" }],
              })
            }
          >
            Adicionar intervalo
          </button>
        </>
      )}
    </fieldset>
  );
}
export function ScheduleEditor({
  value,
  onChange,
}: {
  value: Schedule;
  onChange: (value: Schedule) => void;
}) {
  const [date, setDate] = useState("");
  return (
    <details>
      <summary>Horários e exceções</summary>
      {Object.entries({
        mon: "Segunda-feira",
        tue: "Terça-feira",
        wed: "Quarta-feira",
        thu: "Quinta-feira",
        fri: "Sexta-feira",
        sat: "Sábado",
        sun: "Domingo",
      }).map(([key, label]) => (
        <Day
          key={key}
          label={label}
          value={value.weekly[key]}
          onChange={(day) =>
            onChange({ ...value, weekly: { ...value.weekly, [key]: day } })
          }
        />
      ))}
      <h4>Exceções por data</h4>
      {Object.entries(value.overrides).map(([key, day]) => (
        <div key={key}>
          <Day
            label={key}
            value={day}
            onChange={(day) =>
              onChange({
                ...value,
                overrides: { ...value.overrides, [key]: day },
              })
            }
          />
          <button
            type="button"
            onClick={() => {
              const overrides = { ...value.overrides };
              delete overrides[key];
              onChange({ ...value, overrides });
            }}
          >
            Usar horário semanal nesta data
          </button>
        </div>
      ))}
      <label>
        Data da exceção
        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
      </label>
      <button
        type="button"
        disabled={!date}
        onClick={() => {
          onChange({
            ...value,
            overrides: {
              ...value.overrides,
              [date]: { enabled: false, slots: [] },
            },
          });
          setDate("");
        }}
      >
        Adicionar exceção
      </button>
    </details>
  );
}
