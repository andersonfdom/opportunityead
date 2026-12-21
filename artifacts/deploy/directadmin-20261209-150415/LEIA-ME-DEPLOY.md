# Publicação do Opportunity EAD no DirectAdmin

Destino do site: **https://opportunityead.com**. Backend: **https://opportunityead.com/api**.

O procedimento principal usa React estático no Apache/LiteSpeed e FastAPI no Python Selector/Passenger. Não exige Node no servidor. O código foi preparado localmente; a validação na hospedagem deve ser feita depois do upload. O print mostra `andersondom.com`, mas o domínio a selecionar nesta publicação é **opportunityead.com**.

## 1. Preparar os arquivos no computador

Os pacotes atualizados ficam em `artifacts/deploy/directadmin-DATA-HORA/`:

- `backend-directadmin.zip`: código Python e ferramentas de diagnóstico, sem senhas ou banco.
- `frontend-public-html.zip`: conteúdo para a raiz pública, incluindo `.htaccess`, `index.html`, `assets`, `media` e `theme`.
- `release.json`: tamanho e SHA-256 dos dois arquivos.

Para gerar novamente depois de alterar o código:

```powershell
cd D:\Projetos\opportunityead
.\.runtime\python31317\python.exe tools/prepare_directadmin.py
```

Não use as cópias antigas de `backend/deploy`, `artifacts/deploy/ftp-*` nem os ZIPs antigos. Não envie `.runtime`, `node_modules`, o `.env` local, backups, testes ou toda a pasta do projeto para `public_html`.

## 2. Preparar domínio, HTTPS e pastas

1. No DirectAdmin, selecione **opportunityead.com**. Confira se DNS e certificado SSL atendem esse domínio.
2. Configure o redirecionamento HTTP → HTTPS e `www.opportunityead.com` → `opportunityead.com` no painel. Isso mantém uma única origem para sessões e carrinhos.
3. Faça backup do site e banco atuais antes de substituir a publicação. Preserve o backup fora de `public_html`.
4. O backend fica em `domains/opportunityead.com/public_html/api`, atendido pelo Python Selector/Passenger na URL `/api`.
5. O frontend ficará em `domains/opportunityead.com/public_html`.
6. Crie também `/home/SEU_USUARIO/logs` e `/home/SEU_USUARIO/backups/opportunityead`. Troque `SEU_USUARIO` pelo login Linux da hospedagem. No print aparece `/home/anderson`; confirme no seu painel.

Estrutura final:

```text
/home/SEU_USUARIO/domains/opportunityead.com/
  opportunityead.env       # ambiente privado, FORA de public_html
  public_html/
    .htaccess
    index.html
    assets/
    media/
    theme/
    api/                   # backend + mapeamento do Python Selector
      app_entry.py
      passenger_wsgi.py
      requirements.txt
      check_deploy.py
      run_worker.py
      app/
      scripts/
      tools/
```

A URL pública continua sendo `/api`. Como o código fica dentro da área pública, o arquivo de ambiente **nunca** pode ficar em `public_html` (nem em `public_html/api`): guarde-o em `domains/opportunityead.com/opportunityead.env` e aponte `OPPORTUNITY_ENV_FILE` no painel (seção 5). O Passenger encaminha as requisições de `/api` para o FastAPI; os arquivos de código não são servidos como estáticos.

## 3. Preencher exatamente os campos do print

Na tela **Aplicativos Web / Python**, crie ou edite a aplicação do domínio correto:

| Campo do painel | Valor |
| --- | --- |
| Versão do Python | **3.13.18**, como disponível no print, ou outra 3.13.x oferecida pelo provedor |
| Raiz do aplicativo | `domains/opportunityead.com/public_html/api` |
| URL do aplicativo — domínio | `opportunityead.com` |
| URL do aplicativo — campo à direita | `api` |
| Arquivo de inicialização do aplicativo | `app_entry.py` |
| Ponto de entrada da aplicação | `application` |
| Arquivo de log Passenger | `/home/SEU_USUARIO/logs/opportunityead-passenger.log` |

Clique em **Salvar/Criar**. O painel cria a venv Linux e o mapeamento Passenger. O projeto foi testado localmente com Python 3.13.17; `check_deploy.py` verifica a versão e as dependências efetivamente instaladas em 3.13.18. Não copie o Python Windows para o servidor e não selecione `run.py` como inicializador.

Neste layout o backend fica dentro da área pública, então defina também a **variável de ambiente do aplicativo** `OPPORTUNITY_ENV_FILE=/home/SEU_USUARIO/domains/opportunityead.com/opportunityead.env` (obrigatória; seção 5). Sem ela, o código procuraria o ambiente dentro de `public_html`, o que é inseguro e não deve existir.

Se `opportunityead.com` não aparecer na lista, cadastre/selecione o domínio correto no DirectAdmin antes de continuar. Não publique esta aplicação no domínio `andersondom.com` do exemplo.

## 4. Enviar backend e frontend

1. Envie `backend-directadmin.zip` para `public_html/api` e extraia **seu conteúdo** ali. O caminho final deve ser `public_html/api/passenger_wsgi.py`, sem uma pasta `backend` adicional. O ZIP do frontend não contém a pasta `api/`, então extrair o frontend depois não sobrescreve o backend.
2. Envie também `app_entry.py`. Selecione esse arquivo como inicializador no painel; `application` continua sendo o ponto de entrada. O `passenger_wsgi.py` incluído encaminha para `app_entry.py`. Se o painel regenerar esse arquivo, ele deve carregar `app_entry.py`, nunca a si mesmo.
3. Envie `frontend-public-html.zip` para `public_html` e extraia **seu conteúdo** ali. O caminho final deve ser `public_html/index.html`, sem uma pasta `dist` adicional.
4. Habilite a exibição de arquivos ocultos para confirmar o `.htaccess`. O ZIP contém esse arquivo.
5. Preserve o mapeamento do painel em `public_html/api/.htaccess`. O `.htaccess` do frontend pertence à **raiz** `public_html`; são arquivos diferentes.
6. Se já houver WordPress, mantenha o backup e retire da publicação seus arquivos executáveis e regras antigas na troca definitiva. Não deixe o `.htaccess` do WordPress substituindo o arquivo React. Se houver diretivas de HTTPS ou do provedor, preserve-as ao combinar as configurações.
7. Remova os ZIPs da área pública depois da extração. Em atualizações futuras, preserve `media/new` e as mídias já enviadas pelo administrador.

## 5. Configurar banco e ambiente de produção

Fora da área pública, em `domains/opportunityead.com/`, copie `.env.production.example` (enviado junto do backend) para **`opportunityead.env`** e edite:

```dotenv
DATABASE_URL=mysql+pymysql://USUARIO:SENHA_CODIFICADA@localhost:3306/BANCO?charset=utf8mb4
APP_SECRET=COLOQUE_AQUI_UM_SEGREDO_ALEATORIO_COM_PELO_MENOS_32_CARACTERES
PUBLIC_URL=https://opportunityead.com
CORS_ORIGINS=https://opportunityead.com
COOKIE_SECURE=true
MEDIA_DIR=/home/SEU_USUARIO/domains/opportunityead.com/public_html/media
BACKUP_DIR=/home/SEU_USUARIO/backups/opportunityead
INTEGRATIONS_ENABLED=false
MERCADO_PAGO_SANDBOX=true
```

- Use host, nome completo do banco e usuário fornecidos pelo DirectAdmin. O host pode ser diferente de `localhost`.
- Codifique caracteres especiais da senha na URL, por exemplo `@` → `%40`, `#` → `%23`, `/` → `%2F`, `%` → `%25`. Isso é somente codificação da URL, não alteração da senha.
- Gere o segredo uma vez no terminal da venv com `python -c "import secrets; print(secrets.token_urlsafe(48))"` e cole no arquivo privado. Preserve-o nas próximas atualizações; trocar o segredo afeta tokens pendentes e limites de segurança.
- `PUBLIC_URL` é a origem do **frontend**, sem `/api`. O webhook usa esse valor para compor `/api/webhooks/mercadopago`.
- `MEDIA_DIR` deve apontar exatamente para a pasta `media` publicada. O processo Python precisa poder criar arquivos nela. Use o mesmo proprietário da conta e permissões adequadas, sem `777`.
- Dê permissão `600` ao `opportunityead.env`, `644` aos arquivos de código e `755` às pastas quando suportado pela hospedagem.
- Variáveis configuradas no painel têm prioridade sobre o arquivo. Remova valores antigos conflitantes de `PUBLIC_URL`, `DATABASE_URL`, `COOKIE_SECURE` e `MEDIA_DIR`.
- Neste layout, definir no painel `OPPORTUNITY_ENV_FILE=/home/SEU_USUARIO/domains/opportunityead.com/opportunityead.env` é **obrigatório**: o arquivo fica fora de `public_html`. Um caminho incorreto interrompe a inicialização, sem usar outra configuração silenciosamente. Nunca crie `opportunityead.env` ou `.env` dentro de `public_html` (incluindo `public_html/api`).

**Dados do site:** o ZIP não contém o banco. Se o banco configurado já possui as 25 tabelas `opportunity_*` e o conteúdo migrado, use-o e faça a verificação abaixo. Se vai mudar de banco, exporte o banco de destino já migrado e importe-o em um banco vazio pelo DirectAdmin/phpMyAdmin ou ferramenta de backup. As tabelas WordPress `wp_*` sozinhas não atendem esta aplicação.

`init_db.py` cria tabelas vazias; não cria páginas, produtos nem administrador. Portanto, executar somente esse script não recupera o site. Para uma instalação sem o banco migrado, conclua a importação de conteúdo e conta administrativa antes de considerar o site pronto.

## 6. Instalar dependências pelos botões do print

1. Em **Configuration files**, digite `requirements.txt` no campo e clique em **Adicionar**.
2. Clique em **Executar Pip Install**, selecionando `requirements.txt` se solicitado.
3. Aguarde a conclusão sem erros. A instalação deve ocorrer na venv criada pelo painel, não no Python global.
4. Em **Executar script python**, informe o caminho abaixo e clique em **Executar script**:

```text
/home/SEU_USUARIO/domains/opportunityead.com/public_html/api/check_deploy.py --check-db --check-content --check-media --production
```

O diagnóstico verifica importação das dependências, entrada WSGI, Swagger, banco, tabelas **e colunas**, catálogo, sitemap, conteúdo inicial, administrador ativo e escrita de mídia. Ele não muda dados do banco. O teste de mídia cria e remove um arquivo temporário.

Se a interface não aceitar argumentos, execute primeiro somente `check_deploy.py` pelo botão e use o terminal para a verificação completa. Copie **o comando de ativação da venv mostrado pelo próprio painel**, então:

```bash
cd /home/SEU_USUARIO/domains/opportunityead.com/public_html/api
python --version
python -m pip install -r requirements.txt
python check_deploy.py --check-db --check-content --check-media --production
```

`python install.py` é uma alternativa para instalar e fazer a verificação básica. Ele não altera o `.htaccess`, não cria tabelas e não publica automaticamente. Use o painel para controlar o Passenger.

### Se o botão Pip Install disser que a aplicação está inacessível

Mensagem: `An error occured during installation of modules. Web application is inaccessible by its address "http://opportunityead.com/api". The operation wasn't performed.`

Esse retorno não identifica um pacote com problema: informa que o painel não conseguiu acessar a aplicação e não realizou a operação. A menção a HTTP, sozinha, não demonstra falha no certificado ou no redirecionamento HTTPS. Não desative HTTPS nem mude as versões dos pacotes apenas por essa mensagem.

1. Confira se `install.py`, `requirements.txt`, `check_deploy.py`, `passenger_wsgi.py` e a pasta `app` estão diretamente na **raiz do aplicativo** indicada no painel.
2. No campo **Executar script python** da mesma tela, digite `install.py` e clique em **Executar script**. Se a interface exigir caminho absoluto, use `/home/SEU_USUARIO/domains/opportunityead.com/public_html/api/install.py`. Se escolheu outra raiz, ajuste para a pasta efetivamente configurada. Não coloque `python` antes do nome nesse campo.
3. Esse script usa o interpretador da venv para executar `pip install -r requirements.txt` e, em seguida, `check_deploy.py`. O próprio script não consulta a URL pública. Ele pode instalar os pacotes mesmo com a API ainda sem inicializar. Uma falha posterior de ambiente/configuração deve ser corrigida separadamente.
4. Se houver erro, guarde as últimas linhas da saída, especialmente `ERROR:`, `ModuleNotFoundError`, `RuntimeError` ou o final do traceback, sem credenciais. Elas permitem identificar o problema real.
5. Depois de o diagnóstico básico passar, reinicie no painel e execute a verificação completa de banco/conteúdo/mídia descrita acima.

Se **Executar script** também for bloqueado pelo painel ou exceder o tempo permitido, use Terminal/SSH: ative a venv com o comando exato fornecido pelo DirectAdmin, entre na raiz da aplicação e execute `python install.py`. Se a conta não tiver terminal, peça ao suporte para executar esse comando na venv da aplicação e fornecer o retorno. Não é necessário recriar ou excluir a aplicação.

Se aparecer `RecursionError` e `load_source('wsgi', 'passenger_wsgi.py')` repetidamente, o inicializador está importando a si mesmo. Esse erro foi confirmado no retorno da hospedagem em 26/11/2026, depois de os pacotes serem instalados com sucesso. Envie `app_entry.py`, `passenger_wsgi.py` e `check_deploy.py` do pacote corrigido. Altere o campo **Arquivo de inicialização** para **`app_entry.py`**, mantenha **Ponto de entrada = `application`**, salve e reinicie. Não configure `passenger_wsgi.py` como arquivo a ser carregado pelo próprio wrapper gerado pelo painel.

O retorno dessa hospedagem também informou ausência de arquivo de ambiente e mostrou a raiz `/home/anderson/domains/opportunityead.com/public_html/api`. Se mantiver essa raiz, configure as variáveis diretamente no painel ou crie o arquivo privado `/home/anderson/domains/opportunityead.com/opportunityead.env` (fora de `public_html`) e defina `OPPORTUNITY_ENV_FILE` com esse caminho absoluto. Se já houver variáveis corretas no painel, preserve-as. Banco e segredo não acompanham o ZIP. Não é necessário reinstalar os pacotes se a saída anterior mostrou `Successfully installed` e `OK` para todas as dependências.

Se aparecerem tabelas/colunas ausentes em um banco antigo, faça backup primeiro. Para as atualizações aditivas já previstas pelo projeto, execute na venv:

```bash
PYTHONPATH="$PWD:$PWD/tools" python scripts/upgrade_schema.py
python check_deploy.py --check-db --check-content --check-media --production
```

O script também faz backup em `BACKUP_DIR` antes de alterações. Se ainda indicar colunas ausentes, examine a versão do banco; não apague tabelas para contornar a falha.

## 7. Reiniciar e testar pela internet

Clique em **Salvar** e depois em **Restart/Reiniciar aplicação** na tela/lista de aplicativos Python. Como alternativa, crie/atualize `public_html/api/tmp/restart.txt` pelo gerenciador de arquivos. Faça isso após mudanças em código, pacotes ou ambiente.

Abra em uma janela anônima:

| URL | Resultado esperado |
| --- | --- |
| `https://opportunityead.com/api` | JSON com `status: ok` |
| `https://opportunityead.com/api/health` | JSON com `status: ok` e `database: connected` |
| `https://opportunityead.com/api/site` | JSON com os dados públicos do site |
| `https://opportunityead.com/api/courses?limit=1` | Catálogo JSON e `total` maior que zero |
| `https://opportunityead.com/api/docs` | Swagger carregado, sem erro de schema |
| `https://opportunityead.com/api/openapi.json` | Schema JSON, sem prefixo `/api/api` |
| `https://opportunityead.com/robots.txt` | Texto de robots, não a página React |
| `https://opportunityead.com/sitemap.xml` | XML com páginas e produtos publicados |
| `https://opportunityead.com/cursos/` | Catálogo com imagens; atualizar a página também funciona |
| `https://opportunityead.com/minha-conta/` | Login funcional e sessão preservada após atualizar |
| `https://opportunityead.com/administracao/` | Acesso permitido somente ao administrador |

Depois teste o fluxo completo no navegador:

1. Abrir um produto, adicioná-lo ao carrinho e atualizar a página: o item continua presente.
2. Entrar e sair da conta; abrir diretamente uma URL interna e atualizar com F5.
3. No painel administrativo, enviar uma imagem e abrir a URL retornada: ela deve carregar sem rebuild.
4. Enviar um formulário com dados de homologação; verificar registro e, após habilitar SMTP/fila, recebimento do e-mail.
5. No DevTools → Network, confirmar JSON nas chamadas `/api/*`, sem erros 403/500, HTML inesperado ou redirecionamento para HTTP.
6. Verificar home, catálogo, produto, conta e checkout em desktop e celular.

O build de produção define `VITE_API_URL=https://opportunityead.com/api` em `frontend/.env.production`; o navegador sempre chama esse destino. Em desenvolvimento, o Vite usa o proxy mesma origem `/api` apontado por `API_INTERNAL_URL`. O SSR (`server.mjs`) também usa `API_INTERNAL_URL` para consultar a API interna, sem chamada circular ao próprio frontend. Publique o frontend em `https://opportunityead.com` para preservar os cookies de sessão e a configuração CORS. Se servir o frontend em outra origem, revise CORS e cookies no backend.

**Pendência de conteúdo encontrada na revisão:** `/politica-de-privacidade/` está em rascunho no banco atual, embora seja referenciada pelo rodapé e pelos formulários. Revise o texto e publique essa página pelo administrador antes de abrir a operação ao público. A revisão técnica não publicou nem alterou esse conteúdo.

## 8. Ativar pagamentos, matrículas e e-mail

O site e a API podem carregar enquanto as integrações estão desativadas. Para vender e entregar cursos de ponta a ponta, configure e homologue os serviços:

1. SMTP: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM`, `LEAD_EMAIL`; valide o envio TLS e a entrega.
2. Mercado Pago: `MERCADO_PAGO_ACCESS_TOKEN`, `MERCADO_PAGO_PUBLIC_KEY`, `MERCADO_PAGO_WEBHOOK_SECRET`. Use primeiro credenciais TEST com `MERCADO_PAGO_SANDBOX=true`.
3. Configure no provedor o webhook **https://opportunityead.com/api/webhooks/mercadopago** e confirme recebimento/assinatura, estado e valor do pagamento.
4. Escola Avançada: `ESCOLA_API_URL`, `ESCOLA_API_TOKEN`, `ESCOLA_MEDIA_HOSTS`; valide sincronização e matrícula de homologação.
5. Defina `INTEGRATIONS_ENABLED=true` quando essas configurações estiverem prontas e reinicie a aplicação. Essa chave controla também processamento de e-mails da fila, inclusive recuperação de senha.
6. Cadastre uma tarefa **Cron Jobs** no DirectAdmin, a cada minuto. Use o executável Python absoluto da venv informado pelo painel. Exemplo, substituindo os caminhos:

```cron
* * * * * OPPORTUNITY_ENV_FILE=/home/SEU_USUARIO/domains/opportunityead.com/opportunityead.env /CAMINHO/DA/VENV/bin/python /home/SEU_USUARIO/domains/opportunityead.com/public_html/api/run_worker.py --max-events 20 >> /home/SEU_USUARIO/logs/opportunityead-worker.log 2>&1
```

No formulário Cron Jobs, preencha os cinco campos de tempo com `*` e cole no campo de comando somente a parte a partir de `OPPORTUNITY_ENV_FILE=`. O worker usa travas do banco e processa no máximo 20 eventos por execução; confirme suporte a `SKIP LOCKED` no MySQL/MariaDB da hospedagem. Configure rotação/retenção do log. Variáveis definidas no painel não valem para o cron: por isso o comando define `OPPORTUNITY_ENV_FILE` apontando para o ambiente privado fora de `public_html`.

7. Confira no painel pedidos, fila e mensagens. Eventos `needs_review` ou interrompidos em `running` precisam de conciliação antes de repetir matrícula/envio.
8. Após homologar checkout, webhook, matrícula e e-mails, configure credenciais de produção e `MERCADO_PAGO_SANDBOX=false`; reinicie e faça um teste controlado. Habilitar uma variável sozinha não valida a integração comercial.

## 9. SEO e opção com Node SSR

O pacote `frontend-public-html.zip` executa React no navegador. Preserva telas e consumo da API, mas metadados dinâmicos e status 404 das páginas dependem do JavaScript. Robôs de compartilhamento que não executam JavaScript podem não receber os metadados de cada produto. Para manter o HTML inicial e os status HTTP do SSR existente, é necessário também hospedar `frontend/server.mjs` em Node 24, com `frontend/dist/server`, dependências de produção e acesso à API.

No ambiente Node, configure `PUBLIC_URL=https://opportunityead.com`, `MEDIA_DIR` para a mesma pasta pública, e a porta fornecida pelo provedor (`PORT` ou `FRONTEND_PORT`). A API HTTPS vem da mesma constante compilada usada pelo navegador. O provedor deve mapear `/api` diretamente para o Python antes de enviar `/` ao Node, evitando uma chamada circular ao próprio frontend. O `.htaccess` estático não deve substituir o encaminhamento ao Node nesse modo.

O procedimento principal deste guia é para a tela Python apresentada; a implantação SSR depende de disponibilidade e configuração Node na hospedagem.

## 10. Diagnóstico de erros

| Sintoma | O que verificar |
| --- | --- |
| Tela de erro Passenger / HTTP 500 | Log definido no painel; venv 3.13; dependências; arquivo de ambiente; raiz contendo `app` e `passenger_wsgi.py` |
| `/api/health` responde 503 | Host/porta/senha do MySQL, permissões e acesso ao banco |
| `/api/health` passa e `/api/site` falha | Tabelas/colunas e dados: executar diagnóstico completo |
| API retorna HTML | Domínio errado ou `/api` interceptado pelo fallback React/WordPress; conferir mapeamento do painel |
| Swagger carrega mas schema falha | Usar `app_entry.py` e `passenger_wsgi.py` deste pacote e URL `api`, sem adicionar outro prefixo ao FastAPI |
| Login/carrinho desaparecem | Publicar em `https://opportunityead.com`; redirecionar `www`; cookies Secure; API fixa em `https://opportunityead.com/api` |
| Requisição 403 | Origem/CORS, token CSRF ou WAF; não desabilitar a proteção para contornar |
| Upload conclui mas imagem não abre | `MEDIA_DIR` deve apontar para `public_html/media`, com permissão de escrita e leitura pública |
| robots/sitemap 403 | Remover regras antigas amplas como `FilesMatch` bloqueando todo `.txt/.json`; no layout privado o código não fica na área web |
| Rotas internas 404 ao atualizar | `.htaccess` raiz ausente; suporte a mod_rewrite/AllowOverride no provedor |
| HTTP 500 após trocar `.htaccess` | Conferir log Apache e permissões para `Options`/mod_rewrite com o provedor |
| Site abre sem conteúdo | Banco vazio/não migrado, `/api/site` incompleto, homepage ou catálogo não publicados |
| Recuperação de senha não envia | SMTP, `INTEGRATIONS_ENABLED=true`, cron e estado da fila |

Não envie o arquivo de ambiente nem senhas nos relatos de erro. Compartilhe apenas o status e a mensagem sanitizada do diagnóstico.

Referências oficiais: [campos e ações do CloudLinux Python Selector](https://docs.cloudlinux.com/cloudlinuxos/lve_manager/#python-selector), [requisitos do Python Selector no DirectAdmin](https://docs.cloudlinux.com/cloudlinuxos/cloudlinux_os_components/#python-selector), [FastAPI atrás de proxy](https://fastapi.tiangolo.com/advanced/behind-a-proxy/).
