# Diagnóstico técnico e plano de migração

Data: 12/11/2026. Fonte funcional/visual: `D:/xampp/htdocs/opportunityead.com/`. Referência exclusivamente técnica: `D:/Projetos/elinhoinstrutor/`. Nenhuma implementação é considerada aprovada por este diagnóstico.

## Evidências e limites

O banco de origem foi consultado por conexão direta e transação somente leitura, com snapshot consistente. Foram preservadas 68 tabelas e 8.103 registros em JSONL privado, sem executar SQL de backup. O destino informado foi inspecionado e estava vazio. As consultas não criaram nem alteraram tabelas. Inventários estruturais estão em `docs/audit/`; dados pessoais, credenciais e dumps estão em `artifacts/private/`, ignorado pelo Git.

O tema ativo é `opportunity-ead`. Existem 18 páginas (16 publicadas e duas em rascunho), 193 produtos publicados, um post publicado, dez itens de menu, 84 attachments, um lead privado e cinco usuários. Não há pedidos, pagamentos persistidos, depoimentos ou responsáveis por UF cadastrados. Isso não elimina as respectivas funcionalidades.

109 produtos não possuem preço; 84 possuem preço. São duas origens comerciais: importação da planilha e sincronização Escola Avançada. Os 109 sem preço não podem ganhar preços nem botão de compra artificialmente. Preservar SKU, atributos, descrições e imagens dos demais.

### Integridade da origem

Há evidências concretas de comprometimento: `wp-content/themes/opportunity-ead/inc/class-theme-cache.php` contém código ofuscado com criação de administradores e escrita de arquivos. `class-wp-locale-run.php` e MU loaders buscam payloads em options, metadados e arquivos ocultos. O header contém inclusão adicional de `content-filters.php`. O `functions.php` está ausente tanto na raiz quanto na cópia `public_html`.

Os plugins `wp-cachepress` e `widget-compat-helper` estão listados como ativos. O primeiro contém rotinas de persistência, ocultação/injeção e criação de contas. Esses comportamentos não são requisitos educacionais/comerciais e não serão reproduzidos. Nenhum arquivo original foi removido ou corrigido. Usuários e metadados serão preservados como evidência; não se deve promover automaticamente contas suspeitas a administradores da nova aplicação.

O backup de 15/09/2026 contém o `functions.php` ausente, extraído apenas para consulta. Um backup antigo não comprova sozinho a fidelidade visual do estado atual. A comparação visual final precisa de referência renderizável confiável. O WordPress original não foi inicializado durante a auditoria, pois isso acionaria código com efeitos de escrita.

### Configuração real versus documentação

- Banco: `permalink_structure` vazio; manter compatibilidade com `?page_id=ID`, `?p=ID` e `?product=slug`.
- Base de produtos configurada: `produto`; a documentação fala em `/curso/`. Preservar `/produto/{slug}/` e tratar `/curso/{slug}/` como alias explícito, sem perder links por ID.
- As páginas de privacidade e reembolso são rascunhos. Preservar esse estado; a migração não autoriza publicar texto jurídico não aprovado.
- Settings institucionais possuem apenas WhatsApp. Não inventar destinatário, e-mail público, endereço, link de login, agendamento ou produtos dos planos.
- Mercado Pago cartão e Pix estão habilitados; Checkout Pro está desabilitado. A nova implementação deve reproduzir cartão/Pix, não trocar silenciosamente a modalidade de checkout.
- Escola Avançada está configurada e o webhook `order.updated` está ativo. Matrícula no estado `processing`; cancelamento aciona bloqueio do aluno. Requer revisão de concorrência, idempotência e autenticação do webhook.
- Fluent Forms e FluentBooking estão instalados, inativos, mas têm cinco formulários e um evento de 30 minutos configurados. Preservar definições e registrar a ausência de vínculos ativos; não descartá-los.

## Referência técnica Elinho Instrutor

Backend compacto: `app/main.py` centraliza rotas, erros, CORS e limites; `config.py` carrega `.env`; `database.py` fornece SQLAlchemy 2 e sessões; `models.py`, `schemas.py` e `auth.py` separam persistência, Pydantic e autorização por bearer. Usa `pool_pre_ping`, reciclagem de conexão, timeouts e mensagens de falha sem SQL/credenciais. Não existem camadas próprias de services/repositories no template.

Frontend: React 19, TypeScript 5.9, Vite 7; `src/App.tsx` concentra componentes e estado, `api.ts` tipa contratos e encapsula fetch com timeout e erros. Não possui roteador dedicado, SSR, painel completo nem catálogo educacional. Não copiar fontes, ícones, CSS, contatos, telas, pacotes, regras ou conteúdo do Elinho.

Reaproveitamento: TypeScript, Vite, cliente REST tipado, variáveis de ambiente, sessões de banco, validação e erros seguros. Evoluir para módulos por domínio, CORS explícito, autenticação por usuário e limites persistentes entre workers. O bearer administrativo estático do template não substitui a autenticação de clientes da loja.

## Arquitetura proposta

```text
backend/
  app/
    main.py
    config.py
    database.py
    models/
    schemas/
    repositories/
    services/
    routers/
    integrations/
  migrations/
  scripts/
  tests/
frontend/
  src/
    components/
    pages/
    services/
    hooks/
    types/
    styles/
  public/media/
  scripts/
tools/                 # análise e migração, fora do runtime
docs/                  # evidências sanitizadas, plano e validação
artifacts/private/     # snapshots, backups e relatórios restritos
```

FastAPI + Pydantic + SQLAlchemy + PyMySQL. Tabelas próprias com prefixo `opportunity_`, FKs explícitas e IDs legados únicos; sem manter WordPress como dependência de execução. DDL versionado e explícito, nunca executado automaticamente no startup. Transações para migração, leads, carrinho/pedidos e eventos; outbox para integrações. Dinheiro em Decimal; total calculado no servidor. Pool limitado, pre-ping, recycle e timeouts. Falhas públicas não expõem URL de banco, SQL, tokens ou dados submetidos.

React/TypeScript/Vite, componentes para cabeçalho, rodapé, ícones originais, formulários, cards, carrossel, mapa por UF e catálogo. Manter CSS, breakpoints e estrutura do tema; preservar o logotipo existente. Estado e dados comerciais via API. Renderização pública no servidor ou pré-renderização React com dados reais, hidratação e geração de metadados; páginas privadas sem indexação.

## Migração de conteúdo e banco

1. Validar snapshot, esquema, hashes e contagens. Preservar backup de destino antes de qualquer DDL/DML.
2. Exportar apenas dados de domínio por allowlist. Nunca executar PHP, serialização de objetos, SQL ou JS recuperados do banco.
3. Preservar IDs de origem, slugs, pais, status, ordem, categorias, tags, metadados editoriais, alt text e fontes.
4. Criar novas tabelas sem conflitos de nomes. Migração idempotente, transacional, com relatório de inserções/atualizações/rejeições.
5. Copiar somente mídia editorial validada. Não publicar logs, arquivos `.cache`, dumps, backups, sessões ou arquivos executáveis encontrados em uploads.
6. Preservar lead privado e definições antigas de formulários/calendário com controle de acesso.
7. Não transferir salts, cookies, sessões de WordPress nem contas suspeitas para autenticação ativa. Confirmar contas legítimas antes de habilitá-las; planejar recuperação de acesso sem enviar mensagens durante a auditoria.
8. Credenciais de integrações exclusivamente em `.env` ignorado. `.env.example` usa valores fictícios. Não copiar credenciais para JSON público nem bundle React.

## SEO e URLs

Preservar slugs e referências por ID, mapear categorias, tags e páginas-filhas. O estado de permalinks exige resolver URLs históricas antes de gerar 301. Definir uma URL canônica por conteúdo e não redirecionar carrinho/checkout com perda de query string. Manter textos, headings, alt, imagens e descrições existentes; não criar alegações editoriais.

Gerar sitemap apenas de conteúdo público, robots com exclusão de área privada e metadados por rota. Produtos com preço real podem ter Product/Offer; não emitir oferta fictícia para produto sem preço. Retornar 404 real para conteúdo ausente e manter rascunhos fora de sitemap/API pública. Validar HTML sem JavaScript, canonical, status HTTP e redirecionamentos.

## Plano de testes e critérios de passagem

- Inventário: todas as páginas, produtos, categorias, arquivos e funcionalidades possuem linha na matriz e origem verificável.
- Migração: contagens, IDs, relações, hashes, Unicode, valores monetários, idempotência e rollback. Testes destrutivos somente em banco descartável criado para isso, nunca no banco do usuário.
- APIs: filtros, paginação, detalhes, rascunhos, autorização, falhas de conexão e erros sem segredos.
- Leads: nove esquemas, limites originais, consentimento, honeypot, proteção de origem/CSRF, cinco tentativas por 15 minutos, duplicidade e persistência mesmo quando e-mail falha.
- Commerce: cálculo servidor, produto sem preço, cupom, carrinho, sessão, checkout, cartão/Pix, assinatura e repetição do webhook, mudança de status, estorno/cancelamento e matrícula uma única vez.
- Integrações: contratos com timeouts/retries, credenciais ausentes, falhas e retomada; homologação externa em sandbox antes de ativação real.
- UI: cada página e estado em 360, 390, 768, 1024, 1366 e 1920 px; teclado, Escape, foco, submenus, mapa, carrossel, player lazy e movimento reduzido. Comparação com fonte confiável, não apenas screenshot da nova UI.
- SEO: todas as URLs públicas retornam conteúdo HTML e metadados coerentes; links e mídias sem dependência de WordPress.
- Segurança: autorização administrativa, sessões, CSRF, redaction, conteúdo sanitizado, uploads e ausência de PHP/backdoors no artefato.

Não marcar migração concluída enquanto comparação visual, fluxos comerciais, autenticação e homologação externa estiverem pendentes. O pedido de ambiente sandbox foi apresentado durante a análise; usuário confirmou sandbox e fornecerá configuração local; nenhuma transação ou mensagem real foi executada.

## Versões e referências técnicas

Node 24.20.0 e npm 11.19.0 disponíveis. Python do host: 3.13.15. Python oficial 3.13.17 instalado isoladamente, hash verificado e 32 testes aprovados nesse runtime. A [publicação oficial do Python 3.13.17](https://www.python.org/downloads/release/python-31317/) foi consultada; não declarar compatibilidade apenas por pertencer à série 3.13.

Documentação consultada: [FastAPI modular](https://fastapi.tiangolo.com/tutorial/bigger-applications/), [pool SQLAlchemy](https://docs.sqlalchemy.org/en/20/core/pooling.html), [renderização React](https://react.dev/reference/react-dom/server/renderToString), [PyMySQL](https://pymysql.readthedocs.io/en/latest/).

## Estado posterior à implementação

O diagnóstico acima preserva as observações iniciais. A migração aditiva foi aplicada e repetida sem duplicações; o destino tem 20 tabelas, 193 cursos e 19 conteúdos. React SSR e FastAPI/MySQL funcionam localmente. 32 testes isolados e 218 rotas públicas aprovados nos critérios automatizados. A matriz e MIGRATION_PROGRESS.md registram limitações; não há aceite visual integral ou homologação externa.
