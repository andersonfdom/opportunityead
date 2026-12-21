# Opportunity EAD — React + FastAPI

## Publicar no DirectAdmin

O procedimento atualizado para `https://opportunityead.com/api` está em [backend/DEPLOY.md](backend/DEPLOY.md), com os campos do painel Python, ambiente, banco, frontend, cron e validação pública. Gere os pacotes a partir do código atual com `.\.runtime\python31317\python.exe tools/prepare_directadmin.py`. O frontend desse pacote é estático; a alternativa SSR requer Node e está descrita no guia. O backend fica em uma pasta privada e as mídias são compartilhadas via `MEDIA_DIR`.

Migração em validação. O conteúdo vem do Opportunity EAD; o Elinho Instrutor foi consultado somente para padrões técnicos. O WordPress não é executado pela nova aplicação.

## Executar localmente

Pré-requisitos: Windows x64, Node **24.20.0**, npm **11.19.0**. O Python **3.13.17** está isolado em `.runtime/python31317` e não substitui o Python instalado no computador.

```powershell
cd D:\Projetos\opportunityead
# Preparar outro checkout, caso necessário:
.\tools\setup-runtime.ps1
# Configurar backend/opportunityead.env a partir de .env.example; preservar o existente.
.\tools\start-local.ps1
# Encerrar apenas os processos registrados pelo comando acima:
.\tools\stop-local.ps1
```

Site: `http://localhost:5173`. Conta: `/minha-conta/`. Administração: `/administracao/`. Swagger: `http://127.0.0.1:8000/api/docs`.

O frontend usa sempre **https://opportunityead.com/api**, definido em `frontend/src/services/api.ts`, inclusive no desenvolvimento e no SSR. `VITE_API_URL` e `API_INTERNAL_URL` não alteram esse endereço. A API local continua disponível para testes diretos do backend. Para acessar a API publicada pelo navegador em localhost, o backend precisa permitir essa origem em `CORS_ORIGINS`; cookies `SameSite=Lax` podem impedir sessões entre sites diferentes. Valide login e carrinho no domínio HTTPS de produção.

O acesso inicial do administrador aprovado está no arquivo privado `artifacts/private/administrator-access.txt`. A senha não aparece em logs, documentação ou resposta da API. As outras contas de origem permanecem inativas. A área da conta permite trocar a senha e invalida as outras sessões.

## Arquitetura

- `backend/app/routers`: contratos HTTP públicos, autenticação, loja, administração, CMS, cupons, integrações e SEO.
- `backend/app/services`: validação de formulários, autenticação, preços/cupons, importação e fila de trabalho.
- `backend/app/repositories`: consultas de conteúdo; `models`: SQLAlchemy; `schemas`: Pydantic.
- `frontend/src`: React/TypeScript, componentes dos templates originais e integração REST.
- `frontend/server.mjs`: servidor Node de React SSR; entrega HTML/meta por requisição e encaminha REST ao FastAPI. Não usa PHP/WordPress em runtime.
- `frontend/public/media`: biblioteca copiada. Novos uploads são servidos diretamente dessa biblioteca, sem rebuild.
- `frontend/src/styles/original.css`: CSS original preservado; `behavior.css`: compatibilidade de interações/controles.

O banco de destino usa tabelas `opportunity_*`. Não há DDL no startup. Pool com pre-ping, timeout, reciclagem e parâmetros ocultos. Escritas relacionadas usam transação. Não são importadas sessões, salts ou senhas executáveis de WordPress.

Em homologação/produção, termine TLS no proxy, configure `PUBLIC_URL`/CORS com a origem HTTPS e `COOKIE_SECURE=true`. Se houver proxy na frente do Node, ele deve sobrescrever `X-Real-IP`; liste somente seus IPs em `TRUSTED_PROXY_IPS`. O Node remove cabeçalhos encaminhados pelo visitante e assina a identidade do cliente para o FastAPI, preservando limites de tentativas sem confiar em IP fornecido pelo cliente. O FastAPI deve permanecer na rede interna e ser iniciado com `--no-proxy-headers`.

## Migração e backups

```powershell
# Inspecionar plano; não grava:
.\.runtime\python31317\python.exe backend/scripts/migrate_content.py
# Aplicar conteúdo ausente; preserva registros existentes:
.\.runtime\python31317\python.exe backend/scripts/migrate_content.py --apply
# Atualizações aditivas revisadas, com backup prévio:
.\.runtime\python31317\python.exe backend/scripts/upgrade_schema.py
# Backup consistente de todas as tabelas, esquema e hashes:
.\.runtime\python31317\python.exe tools/backup_target.py
# Verificar um backup sem restaurar:
.\.runtime\python31317\python.exe tools/restore_target.py CAMINHO_DO_BACKUP
```

Restauração exige `RESTORE_DATABASE_URL` apontando para **outro banco vazio** e `--apply`. O script recusa o banco original e o destino atual; nunca remove tabelas. A biblioteca `frontend/public/media` também deve ser incluída no backup de implantação. Os seis backups `.wpress` originais permanecem intocados.

O snapshot privado contém os dados completos da origem para contingência. Apenas dados de domínio revisados são importados para o runtime. Evidências de código comprometido são preservadas como arquivos inertes, sem execução.

## Integrações e fila

`INTEGRATIONS_ENABLED=false` mantém Mercado Pago, Escola Avançada e SMTP desabilitados. O arquivo efetivo é `backend/opportunityead.env`, com fallback para `.env`. As chaves TEST do Mercado Pago foram recuperadas e verificadas: cartão/reembolso e Pix/cancelamento passaram no sandbox. SMTP local com TLS foi configurado e testado em caixa de captura. Nenhuma credencial de produção da origem foi reutilizada para pagamentos/matrículas/e-mail.

Configure as variáveis documentadas em `.env.example`, usando credenciais de sandbox. `PUBLIC_URL` deve ser a URL HTTPS de homologação que receberá webhooks. Configure a assinatura do webhook Mercado Pago. `ESCOLA_MEDIA_HOSTS` limita os hosts HTTPS autorizados para download das capas do catálogo. Não coloque tokens no frontend.

```powershell
# Processa no máximo um evento; retorna disabled enquanto a integração está desligada.
.\.runtime\python31317\python.exe backend/scripts/run_outbox.py
```

O worker registra `running` antes de chamar provedores. Falhas ambíguas vão para `needs_review`; eventos interrompidos em `running` exigem reconciliação. Não há repetição automática de matrícula após resultado incerto. O modo `--loop --interval 30` permite execução contínua sob supervisor; permanece inativo enquanto as integrações estiverem desligadas. O painel permite registrar conciliação com auditoria.

Pagamentos usam preço calculado pelo servidor e idempotência do provedor. Cartão é tokenizado pelo SDK oficial no navegador; PAN/CVV não passam pelo backend. Notificações têm assinatura, conferência de moeda/valor/referência e deduplicação. Cancelamento/reembolso exigem confirmação no painel e validação do estado do provedor. Pedidos sem ID confirmado do provedor precisam ser reconciliados antes dessas operações.

Referências: [tokenização oficial](https://www.mercadopago.com.br/developers/pt/docs/checkout-api-payments/integration-configuration/card/integrate-via-cardform/introduction), [reembolso](https://www.mercadopago.com.br/developers/pt/reference/online-payments/checkout-api-payments/create-refund/post), [cancelamento](https://www.mercadopago.com.br/developers/pt/reference/online-payments/checkout-api-payments/create-cancellation/put).

## Verificação

```powershell
.\.runtime\python31317\python.exe -m pytest backend/tests -q
npm --prefix frontend run build
# Com API e SSR em execução, somente leitura:
.\.runtime\python31317\python.exe tools/validate_site.py
.\.runtime\python31317\python.exe tools/validate_migration.py
.\.runtime\python31317\python.exe tools/validate_artifacts.py
```

Testes unitários usam SQLite isolado; restauração e concorrência foram verificadas também em contêineres MySQL separados, sem pedidos/clientes de teste no banco de destino. `docs/audit/site-validation.json` registra HTTP, SSR, canonical, mídias e links por rota. Evidências de interface ficam em `artifacts/screenshots`.

## Limites de aceite

Consulte `MIGRATION_PROGRESS.md` e `docs/TRACEABILITY_MATRIX.md`. Chamadas diretas de cartão/reembolso e Pix/cancelamento passaram no sandbox; o SMTP passou em captura local. Faltam homologação do checkout integrado/webhook e sincronização/matrícula na Escola Avançada. A origem não pode ser inicializada com segurança por causa do código suspeito encontrado; a comparação integral com WordPress em execução precisa de uma cópia confiável. A política de privacidade e a política de devolução estão em rascunho na origem e continuam sem publicação. Não houve publicação do novo site, alteração de DNS ou cutover.

Procedimentos de configuração, operação, backup, retenção e cutover: [OPERATIONS.md](docs/OPERATIONS.md).
