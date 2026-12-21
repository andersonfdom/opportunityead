# Corrigir a inicialização no DirectAdmin

O log de 26/11/2026 confirma que os pacotes foram instalados em Python 3.13.18. A falha seguinte é `RecursionError`: o arquivo `passenger_wsgi.py` está carregando ele mesmo com `load_source('wsgi', 'passenger_wsgi.py')`.

## 1. Enviar a correção

Na raiz atual mostrada pelo seu log, `/home/anderson/domains/opportunityead.com/public_html/api/`, envie estes arquivos do pacote de correção:

- `app_entry.py`: novo inicializador da aplicação.
- `passenger_wsgi.py`: substitui o inicializador com recursão.
- `check_deploy.py`: diagnóstico atualizado.

Os arquivos devem ficar diretamente em `api`, junto de `requirements.txt` e da pasta `app`. Preserve os demais arquivos do backend, mídias e banco. Não é necessário reenviar o frontend nem executar `install.py` novamente, pois as dependências já foram instaladas.

## 2. Corrigir os campos do painel

| Campo | Valor para a instalação atual |
| --- | --- |
| Raiz do aplicativo | `domains/opportunityead.com/public_html/api` |
| Domínio | `opportunityead.com` |
| Caminho da URL | `api` |
| Python | `3.13.18` |
| Arquivo de inicialização | **`app_entry.py`** |
| Ponto de entrada | **`application`** |

Clique em **Salvar**. Esse ajuste substitui a orientação anterior que indicava `passenger_wsgi.py` no campo de inicialização. O painel pode continuar criando seu arquivo `passenger_wsgi.py`; ele deve encaminhar para `app_entry.py`, sem carregar a si mesmo.

Se após salvar o painel mantiver a linha `load_source('wsgi', 'passenger_wsgi.py')`, confirme que o campo foi salvo como `app_entry.py` e reenvie o `passenger_wsgi.py` deste pacote. Não use um inicializador antigo.

## 3. Conferir as variáveis de ambiente

O diagnóstico também informou `Arquivo de ambiente: ausente`. Isso não significa que variáveis do painel estejam ausentes: se já estiverem preenchidas corretamente, preserve-as.

Para a instalação atual dentro de `public_html`, configure as variáveis diretamente no painel ou mantenha o arquivo de configuração **fora da área pública**. Para usar arquivo:

1. Crie `/home/anderson/domains/opportunityead.com/opportunityead.env`, ao lado de `public_html`, a partir do exemplo abaixo.
2. Preencha os dados reais do banco e um segredo aleatório de pelo menos 32 caracteres. Preserve um segredo existente, se já usado por esta aplicação.
3. Em **Environment variables / Variáveis de ambiente** do aplicativo Python, adicione:

```text
Nome: OPPORTUNITY_ENV_FILE
Valor: /home/anderson/domains/opportunityead.com/opportunityead.env
```

Exemplo do arquivo privado, substituindo os valores entre `<...>`:

```dotenv
DATABASE_URL=mysql+pymysql://<USUARIO>:<SENHA_CODIFICADA>@<HOST>:3306/<BANCO>?charset=utf8mb4
APP_SECRET=<SEGREDO_ALEATORIO_COM_PELO_MENOS_32_CARACTERES>
PUBLIC_URL=https://opportunityead.com
CORS_ORIGINS=https://opportunityead.com
COOKIE_SECURE=true
MEDIA_DIR=/home/anderson/domains/opportunityead.com/public_html/media
BACKUP_DIR=/home/anderson/backups/opportunityead
INTEGRATIONS_ENABLED=false
MERCADO_PAGO_SANDBOX=true
```

A senha precisa de percent-encoding na URL se contiver caracteres como `@` (`%40`), `#` (`%23`) ou `/` (`%2F`). Não use `opportunityead.env` de exemplo com os placeholders intactos. Não coloque o arquivo com senhas dentro de `public_html/api`. Variáveis definidas diretamente no painel têm prioridade sobre o arquivo.

## 4. Reiniciar e validar

1. Salve e clique em **Reiniciar / Restart**.
2. Em **Executar script python**, execute primeiro:

```text
check_deploy.py --production
```

3. Se a interface exigir caminho absoluto, use:

```text
/home/anderson/domains/opportunityead.com/public_html/api/check_deploy.py --production
```

4. Depois da verificação básica passar, execute:

```text
check_deploy.py --check-db --check-content --check-media --production
```

5. Abra `https://opportunityead.com/api` e `https://opportunityead.com/api/health`. A primeira deve retornar `status: ok`; a segunda também deve indicar `database: connected`.

Se houver outra falha, envie a saída do diagnóstico sem senhas. A correção remove a recursão; banco, ambiente e roteamento público ainda precisam passar na verificação do servidor.

O layout privado recomendado para uma publicação nova continua documentado em `DEPLOY.md`. Este procedimento conserva a raiz atual para corrigir a aplicação sem refazer a venv ou mover arquivos no servidor.
