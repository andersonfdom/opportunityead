from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Option(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str = Field(max_length=200)
    value: str = Field(min_length=1, max_length=500)


class FormField(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["text", "email", "textarea", "select", "columns", "submit"]
    name: str = Field(default="", max_length=100, pattern=r"^[a-zA-Z0-9_.-]*$")
    label: str = Field(default="", max_length=500)
    placeholder: str = Field(default="", max_length=500)
    required: bool = False
    max_length: int = Field(default=500, ge=1, le=10000)
    mask: str = Field(default="", max_length=50, pattern=r"^[9 ()+./-]*$")
    options: list[Option] = Field(default_factory=list, max_length=500)
    columns: list[list["FormField"]] = Field(default_factory=list, max_length=6)

    @model_validator(mode="after")
    def constraints(self):
        if self.type not in {"columns", "submit"} and (
            not self.name or self.name == "company_website"
        ):
            raise ValueError("Nome do campo inválido")
        if self.type == "select" and (
            not self.options
            or len({o.value for o in self.options}) != len(self.options)
        ):
            raise ValueError("Opções inválidas ou duplicadas")
        if self.type != "columns" and self.columns:
            raise ValueError("Colunas disponíveis somente em agrupamentos")
        return self


class FormDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fields: list[FormField] = Field(min_length=1, max_length=100)
    submit_label: str = Field(min_length=1, max_length=200)
    confirmation: str = Field(min_length=1, max_length=2000)
    hide_form: bool = True

    @model_validator(mode="after")
    def bounded_tree(self):
        names, count = set(), 0

        def walk(fields, depth=0):
            nonlocal count
            if depth > 5:
                raise ValueError("Agrupamentos muito profundos")
            for field in fields:
                count += 1
                if count > 100:
                    raise ValueError("Limite de 100 campos")
                if field.type == "columns":
                    for column in field.columns:
                        walk(column, depth + 1)
                elif field.type != "submit":
                    if field.name in names:
                        raise ValueError("Nome de campo duplicado")
                    names.add(field.name)

        walk(self.fields)
        return self
