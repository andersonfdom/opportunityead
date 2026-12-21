# Operação e implantação

Estado em 13/11/2026: aplicação local funcional, sem publicação/DNS. A homologação de webhook/Escola Avançada e o aceite visual continuam necessários.

## Configuração efetiva

Python e Node leem `backend/opportunityead.env` automaticamente; `OPPORTUNITY_ENV_FILE` permite outro caminho. Na ausência dele, usam `.env` na raiz. Variáveis do processo têm precedência. O arquivo solicitado foi criado e a configuração anterior preservada. Arquivos `.env` estão ignorados; `.env.example` não contém credenciais.

As credenciais TEST recuperadas da origem foram verificadas. `MERCADO_PAGO_SANDBOX=true` exige chaves com esse prefixo neste ambiente. O teste direto no provedor aprovou cartão, consulta e reembolso e criou/cancelou Pix, sem pedidos no banco da aplicação. Isso ainda não comprova checkout completo pelo navegador nem entrega de webhook.

`INTEGRATIONS_ENABLED=false` permanece. Faltam URL HTTPS de homologação, assinatura de webhook Mercado Pago e URL/token de sandbox da Escola Avançada. A assinatura é emitida pelo painel do provedor; não pode ser inventada pelo aplicativo. Credenciais de produção não substituem as de sandbox.

## SMTP local

`tools/setup-mail-sandbox.py` configura Mailpit em Docker, limitado a 127.0.0.1, com TLS validado. Não há relay externo. O certificado é confiado apenas pelo cliente SMTP via `SMTP_CA_FILE`; a verificação TLS não é desativada. Nenhuma autoridade foi instalada no sistema.

```powershell
.\.runtime\python31317\python.exe tools/setup-mail-sandbox.py
```

O comando informa a URL da caixa de teste e reinicia o contêiner existente. Configuração e volume persistem após encerramento. Para SMTP real, configure servidor/remetente/credenciais próprios e remova `SMTP_CA_FILE` se o servidor usar certificado público. Recuperação de senha, leads e agenda compartilham esse serviço.

## Execução e fila

Use Node 24.20.0, npm 11.19.0 e Python 3.13.17. `tools/setup-runtime.ps1` verifica versões/hash, instala dependências fixadas e compila React/SSR. `tools/start-local.ps1` inicia processos ocultos; `tools/stop-local.ps1` encerra somente os processos registrados, conferindo caminho e instante de início.

Em servidor Windows, supervisione Node (`frontend/server.mjs`), Uvicorn (`app.main:app --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers`) e worker. Use a raiz como diretório de trabalho da API/worker e `frontend` para Node. Não exponha a API interna.

```powershell
# Uma operação, ou disabled/idle:
.\.runtime\python31317\python.exe backend/scripts/run_outbox.py
# Processo contínuo com encerramento por SIGINT/SIGTERM:
.\.runtime\python31317\python.exe backend/scripts/run_outbox.py --loop --interval 30
```

O worker persiste o claim, trava a linha durante processamento e usa SKIP LOCKED no MySQL. Interrupções e respostas ambíguas não são repetidas automaticamente. “Envios e matrículas” permite registrar evidência e confirmar conclusão ou liberar nova tentativa após verificar ausência de efeito no provedor. A auditoria guarda administrador, instante, ação e evidência. Não registrar tokens/senhas na evidência.

“Consultar pagamento” pesquisa no provedor quando falta ID. Só aceita uma tentativa com o UUID do pedido nos metadados e confere referência/moeda/valor; não cria cobrança. Múltiplos resultados exigem conferência. Cancelamento e reembolso são ações explícitas.

## HTTPS e monitoramento

O proxy HTTPS deve encaminhar ao Node em 127.0.0.1:5173, sobrescrever X-Real-IP, limitar corpo/tempo e usar certificado válido. Configure PUBLIC_URL, CORS_ORIGINS, COOKIE_SECURE=true e somente IPs reais do proxy em TRUSTED_PROXY_IPS. O Node assina o IP encaminhado à API. Não usar curingas de CORS.

Monitore `/api/health` (200/banco conectado), SSR da página inicial, erros 5xx, espaço livre, validade TLS, backups e filas running/needs_review. Logs ficam em `artifacts/private/logs`; payloads e credenciais dos provedores não são registrados publicamente.

## Backup e retenção

```powershell
.\.runtime\python31317\python.exe tools/backup_target.py
.\.runtime\python31317\python.exe tools/backup_media.py
```

O snapshot MySQL é consistente e somente leitura, com esquema e hashes. O backup de mídia confere cada arquivo após compactação. Faça cópia protegida fora do servidor antes do cutover; nenhum destino externo está configurado e nenhum upload foi realizado.

Restaure somente em outro banco vazio: configure RESTORE_DATABASE_URL e execute `tools/restore_target.py CAMINHO --apply`. O ensaio real em MySQL 8.4.13 restaurou 25 tabelas e comparou integralmente valores e contagens: zero divergências. O backup de 1.114 arquivos públicos também passou na conferência de hashes.

Retenção conservadora: sem expurgo automático de pedidos, leads, usuários, auditoria ou backups. Tokens/sessões expirados não autorizam acessos, mas seus registros são preservados. Prazos de eliminação/arquivamento dependem da política do responsável e de autorização para exclusão.

## Cutover e retorno

1. Homologar webhook, checkout integrado, Escola Avançada e SMTP no ambiente escolhido; comparar telas e estados com a referência aprovada.
2. Resolver políticas em rascunho e configurações comerciais ausentes, sem inventar textos, preços ou links.
3. Registrar janela, fazer backup MySQL/mídia/configuração, congelar escritas na origem e conferir diferenças antes de importar incrementos.
4. Configurar domínio/HTTPS/proxy/monitoramento, testar endereço final e depois direcionar tráfego. A nova aplicação não executa WordPress.
5. Em falha, retirar tráfego e preservar pedidos/filas para conciliação. Restaurar em banco separado, nunca por cima de registros novos. A contingência WordPress exige cópia previamente saneada.

Referências: [busca de pagamentos](https://www.mercadopago.com.br/developers/pt/docs/subscriptions/additional-content/payment-management), [testes Payments](https://www.mercadopago.com.br/developers/pt/docs/checkout-api-payments/integration-test/make-test-purchase), [Mailpit Docker](https://mailpit.axllent.org/docs/install/docker/), [SMTP TLS](https://mailpit.axllent.org/docs/configuration/smtp/), [Akismet](https://akismet.com/developers/detailed-docs/comment-check/).

## Pacote para revisão

`tools/prepare_release.py` gera ZIP com código, build SSR, mídias públicas e documentação. O arquivo inclui manifesto SHA256 e é conferido após compactação. Exclui configurações privadas, credenciais, snapshots, logs e node_modules. Ainda exige configuração do ambiente e instalação das dependências; não representa publicação ou aprovação para produção.
