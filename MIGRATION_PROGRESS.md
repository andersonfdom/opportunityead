# Migração Opportunity EAD

Atualizado em 13/11/2026. **Aplicação local implementada e em homologação; migração ainda não aceita como concluída nem publicada.**

## Regras preservadas

- WordPress Opportunity EAD é a referência funcional/visual; Elinho somente arquitetura. Nenhum arquivo desses projetos foi modificado. Conferência: 4.150 arquivos monitorados, zero alterações.
- Origem não inicializada devido aos loaders/código que criam administradores. Templates revisados foram extraídos/renderizados isoladamente, sem bootstrap PHP, escrita ou rede.
- Administrador autorizado: contato@opportunityead.com. Cinco usuários históricos preservados inativos. Acesso inicial guardado somente em arquivo privado ignorado.
- MySQL recebe alterações aditivas com backup prévio. Nenhuma tabela/registro da origem foi excluído. Sem DNS/cutover.
- Sandbox autorizado pelo usuário. Chaves de produção não utilizadas nos testes. Integrações públicas continuam desligadas.

## Fases e evidências

| Fase | Resultado |
|---|---|
| 1. Análise WordPress | 68 tabelas, arquivos, plugins, conteúdos, contratos e mídia inventariados |
| 2. Referência Elinho | Arquitetura analisada; nenhuma cópia visual |
| 3. Planejamento | Diagnóstico, inventários e matriz produzidos antes do desenvolvimento |
| 4. Estrutura | React/TypeScript/Vite/SSR Node; FastAPI modular; versões exigidas disponíveis |
| 5. Backend | Conteúdo, formulários, loja, conta, CMS, importação, cupons, agenda e integrações implementados |
| 6. Frontend | Templates originais, dados REST, SSR, loja/conta/admin; aceite visual integral pendente |
| 7. Migração | 193 cursos, 19 conteúdos, 1.095 arquivos editoriais, relacionamentos e definições preservados |
| 8. MySQL | 25 tabelas próprias, zero relações órfãs e zero divergências de status/chaves de importação |
| 9. Testes | Testes isolados, 218 rotas/86 imagens, concorrência MySQL, restauração e sandbox registrados |
| 10. Encerramento | Operação documentada; publicação/aceite dependem dos itens ao fim deste documento |

## Conteúdos e funcionalidades

- 18 páginas (16 publicadas e 2 rascunhos) e 1 post; 193 cursos (109 sem preço e 84 com preço). Nenhum preço inventado.
- 8 categorias/taxonomias, 193 vínculos de cursos, 1 vínculo editorial, 10 itens de menu e 84 anexos registrados com variantes.
- 1 lead histórico, 44 definições preservadas, 5 formulários Fluent e 1 evento de agenda importados. Formulários/agenda continuam inativos como na origem.
- Nove formulários Opportunity: contratos, validação, consentimento, CSRF, origem, honeypot, limites e idempotência; fila transacional de notificação.
- Fluent Forms: componentes independentes de PHP, campos/colunas/opções/máscaras/obrigatoriedade/confirmações, editor e gestão de envios. Nenhuma submissão histórica existia.
- FluentBooking: disponibilidade semanal/exceções, fuso, antecedência, capacidade, reserva, remarcação, cancelamento, token privado, ICS e notificação. Nenhuma reserva histórica existia. Intervalos PHP indexados normalizados sem alterar horários.
- Loja: carrinho persistido, cálculo no servidor, cupons e reservas de limite, checkout idempotente, pedidos privados, cartão tokenizado no navegador e Pix.
- Pagamentos: assinatura/expiração do webhook, conferência de moeda/valor/referência/UUID, deduplicação, consulta, cancelamento e reembolso. Pesquisa de tentativas incertas só vincula um resultado inequivocamente correspondente; não cria cobrança.
- Escola Avançada: catálogo/aulas/capas/SKU, localização/criação de aluno, matrícula, notificação e bloqueio segundo contrato recuperado. Homologação real pendente.
- Conta: login/logout, recuperação, dados/endereço, troca de senha e invalidação de sessões. Cadastro público continua desabilitado.
- CMS: páginas/posts/cursos, SEO/mídia/taxonomias, menus, canais/planos, leads, depoimentos/másteres, cupons, comentários e fila. Akismet opcional implementado e desabilitado; respostas inválidas não aprovam comentários.
- Fila: claim persistido antes de efeitos externos, trava de linha, modo contínuo e conciliação administrativa com evidência/auditoria. Resultados ambíguos não são repetidos automaticamente.
- SEO: SSR, canonical/metas/dados estruturados, sitemap/robots, 301 por IDs/taxonomias, 404 verdadeiro e rascunhos excluídos. CSS original confere byte a byte.
- 90 operações OpenAPI documentadas, além de webhook/sitemap/robots. Aplicação não depende de WordPress em runtime.

## Configuração automática solicitada

- Criado `backend/opportunityead.env`, usado automaticamente por Python/Node; `.env` anterior preservado como fallback. `*.env` ignorado; exemplos sem credenciais.
- Recuperadas exclusivamente as chaves TEST do Mercado Pago. Autenticação validada e pagamentos em sandbox executados com cartões oficiais de teste.
- SMTP Mailpit local configurado com TLS validado, sem relay externo. Envio real do worker capturado na caixa de teste.
- Permanecem ausentes assinatura de webhook, URL HTTPS de homologação e configuração de sandbox da Escola Avançada. `INTEGRATIONS_ENABLED=false` preservado.

## Testes executados

- Python 3.13.17 oficial com SHA256 conferido; Node 24.20.0 e npm 11.19.0. Build TypeScript/client/SSR aprovado.
- 42 testes isolados aprovados; a suíte cobre permissões, formulários, CSRF, privacidade, idempotência, cupons, pedidos, webhook, fila, agenda, edição, conciliação e antispam. Resultado atualizado em `docs/audit/tests.xml`.
- 218 rotas sem falhas HTTP/SSR e 86 imagens sem erro. Um único destino herdado inválido: política de privacidade em rascunho, referenciada repetidamente pelo rodapé. Não publicada automaticamente.
- Matriz responsiva anterior: 27 rotas × 6 larguras = 162 verificações sem overflow/erro de H1/imagens. Isso não equivale a comparação pixel a pixel com WordPress confiável.
- MySQL isolado: duas reservas concorrentes para capacidade 1 produziram HTTP 201/409 e exatamente uma reserva. Banco protegido não recebeu dados de teste.
- Restauração real em MySQL 8.4.13: 25 tabelas, contagens e conteúdo integral conferidos, zero divergências. Backup de 1.114 arquivos públicos compactado e verificado por hashes.
- Mercado Pago: tokenização HTTP 201; cartão aprovado, consulta e reembolso; Pix pendente e cancelamento. Todos os pagamentos retornaram live_mode=false. Testes diretos no provedor, sem pedidos no MySQL de destino e sem testar webhook externo.
- SMTP: um envio do worker entregue ao Mailpit com TLS; nenhuma mensagem entregue a destinatário externo.
- Artefatos, logs e CSS verificados em `docs/audit/artifact-validation.json`. Capturas em `artifacts/screenshots`.

## Pendências de aceite

1. Configurar assinatura/URL HTTPS de webhook e homologar o checkout integrado de ponta a ponta; configurar sandbox da Escola Avançada para validar sincronização, matrícula/notificação/bloqueio.
2. Concluir comparação visual de todas as páginas e estados com referência confiável. O diretório WordPress indicado pelo usuário continua sendo a fonte; sua instalação comprometida não foi inicializada.
3. Publicar políticas legais somente com conteúdo/status aprovado; configurar planos/canais e link público de agenda que estavam ausentes na origem.
4. Validar SMTP de entrega no ambiente escolhido, supervisão, monitoramento e backup externo; executar implantação/cutover após aceite. Procedimento preparado em `docs/OPERATIONS.md`.
5. Homologar Akismet se o responsável decidir habilitar o plugin originalmente inativo. Dados históricos preservados, sem transmissão externa de comentários nesta execução.

A retenção não executa expurgo automático: registros/backups são preservados até definição de política e autorização para exclusão. Documentos de rastreabilidade não classificam homologação pendente como concluída.

## Última validação — 13/11/2026

- 42 testes aprovados, sem falhas; build React/SSR aprovado.
- Painel da agenda revisto após normalização dos arrays PHP: dias úteis 11h–21h, duração 30 minutos, antecedência 240 minutos, capacidade 1 e finais de semana indisponíveis. Salvamento da configuração preservada confirmado; agenda continua inativa.
- Login/sessão/logout administrativo conferidos; zero erros de console na revisão final. Evidência em `docs/audit/native-ui-validation.json` e `artifacts/screenshots/admin-agenda-final.png`.
- 229 artefatos/logs conferidos sem credenciais configuradas; CSS original idêntico à fonte.
- Pacote de revisão preparado por `tools/prepare_release.py`, com manifesto e verificação de hashes; localização/hash registrados em `docs/audit/release-package.json`. Não contém .env, snapshots privados ou credenciais e não representa publicação.
- Restam os itens de aceite acima. Configuração externa foi solicitada ao responsável; nenhuma credencial foi inventada.

O pacote final foi extraído e executado em portas loopback separadas, usando Python 3.13.17 e Node 24.20.0: inicial, catálogo (193 cursos), institucional, health, CSS dos formulários/agenda e imagem retornaram HTTP 200. Sem runtime WordPress e sem escrita no banco nesse ensaio. Evidência vinculada ao SHA256 do ZIP em `docs/audit/release-validation.json`. Dependências Windows CPython 3.13 verificadas por resolução pip sem instalar/alterar o ambiente.

Serviços locais da aplicação e contêineres de validação foram encerrados ao finalizar; dados e volumes foram preservados. Para reabrir o site, execute `tools/start-local.ps1`; para a caixa SMTP de testes, execute `tools/setup-mail-sandbox.py`.
