# Mapeamento do banco

68 tabelas de origem, 8.103 registros. Destino vazio na inspeção inicial; agora contém 20 tabelas próprias, conforme `audit/migration-validation.json`. Relações/colunas/chaves exatas em `audit/source-schema.json`. Tabelas WordPress usam principalmente relações lógicas por IDs; novas FKs serão explícitas. Nenhuma exclusão ou alteração na origem. Esquema/conteúdo de destino criados aditivamente, com backup.

| Tabela original | Registros exatos no snapshot | Engine | Destino/estratégia |
|---|---|---|---|
| wp_actionscheduler_actions | 493 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_actionscheduler_claims | 0 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_actionscheduler_groups | 6 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_actionscheduler_logs | 1455 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_commentmeta | 0 | InnoDB | opportunity_legacy_definitions (comentário preservado/moderável) |
| wp_comments | 1 | InnoDB | opportunity_legacy_definitions (comentário preservado/moderável) |
| wp_fcal_bookings | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_booking_activity | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_booking_hosts | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_booking_meta | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_calendars | 1 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_calendar_events | 1 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_fcal_meta | 1 | InnoDB | opportunity_legacy_definitions + snapshot privado; motor de reservas pendente |
| wp_ff_scheduled_actions | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_entry_details | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_forms | 5 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_form_analytics | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_form_meta | 35 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_logs | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_submissions | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_fluentform_submission_meta | 0 | InnoDB | opportunity_legacy_definitions + snapshot privado; execução Fluent Forms inativa |
| wp_hostinger_reach_carts | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_hostinger_reach_contact_lists | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_hostinger_reach_forms | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_links | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_options | 490 | InnoDB | opportunity_settings (allowlist); segredos apenas em ambiente |
| wp_postmeta | 4360 | InnoDB | opportunity_pages/courses/testimonials/masters/leads; arquivos em frontend/public/media; snapshot privado |
| wp_posts | 317 | InnoDB | opportunity_pages/courses/testimonials/masters/leads; arquivos em frontend/public/media; snapshot privado |
| wp_termmeta | 7 | InnoDB | opportunity_categories, opportunity_course_categories, opportunity_page_categories e opportunity_settings (menus) |
| wp_terms | 22 | InnoDB | opportunity_categories, opportunity_course_categories, opportunity_page_categories e opportunity_settings (menus) |
| wp_term_relationships | 398 | InnoDB | opportunity_categories, opportunity_course_categories, opportunity_page_categories e opportunity_settings (menus) |
| wp_term_taxonomy | 22 | InnoDB | opportunity_categories, opportunity_course_categories, opportunity_page_categories e opportunity_settings (menus) |
| wp_usermeta | 80 | InnoDB | opportunity_users/addresses após validar legitimidade; sessões não ativadas |
| wp_users | 5 | InnoDB | opportunity_users/addresses após validar legitimidade; sessões não ativadas |
| wp_wc_admin_notes | 82 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_wc_admin_note_actions | 110 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_wc_category_lookup | 7 | InnoDB | catálogo/atributos; índices derivados reconstruídos |
| wp_wc_customer_lookup | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_wc_download_log | 0 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_wc_orders | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_orders_meta | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_addresses | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_coupon_lookup | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_operational_data | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_product_lookup | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_stats | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_order_tax_lookup | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_wc_product_attributes_lookup | 0 | InnoDB | catálogo/atributos; índices derivados reconstruídos |
| wp_wc_product_download_directories | 2 | InnoDB | catálogo/atributos; índices derivados reconstruídos |
| wp_wc_product_meta_lookup | 193 | InnoDB | catálogo/atributos; índices derivados reconstruídos |
| wp_wc_rate_limits | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_wc_reserved_stock | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_wc_tax_rate_classes | 2 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_wc_webhooks | 1 | InnoDB | contrato de integração + ambiente; não expor tokens |
| wp_woocommerce_api_keys | 1 | InnoDB | contrato de integração + ambiente; não expor tokens |
| wp_woocommerce_attribute_taxonomies | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_woocommerce_downloadable_product_permissions | 0 | InnoDB | catálogo/atributos; índices derivados reconstruídos |
| wp_woocommerce_log | 0 | InnoDB | arquivo histórico privado; opportunity_outbox + logs sanitizados; histórico no snapshot privado |
| wp_woocommerce_order_itemmeta | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_woocommerce_order_items | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_woocommerce_payment_tokenmeta | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_woocommerce_payment_tokens | 0 | InnoDB | opportunity_orders (itens/valores imutáveis em JSON) + opportunity_payment_events |
| wp_woocommerce_sessions | 6 | InnoDB | não ativar sessões legadas; opportunity_carts novas |
| wp_woocommerce_shipping_zones | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_woocommerce_shipping_zone_locations | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_woocommerce_shipping_zone_methods | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_woocommerce_tax_rates | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |
| wp_woocommerce_tax_rate_locations | 0 | InnoDB | preservar backup; mapear configuração relevante, sem importar tabelas WP para runtime |

Relações centrais: posts.post_parent → posts.ID; postmeta.post_id → posts.ID; term_relationships.object_id → posts.ID; term_relationships.term_taxonomy_id → term_taxonomy; term_taxonomy.term_id → terms; usermeta.user_id → users.ID. Metadados ligam attachments, menus, SKU, horas e configurações de checkout. Hashes/sessões/secrets não são dados públicos.

## Tabelas efetivamente criadas

| Tabela de destino | Registros na conferência |
|---|---|
| opportunity_carts | 1 |
| opportunity_categories | 8 |
| opportunity_coupon_uses | 0 |
| opportunity_coupons | 0 |
| opportunity_course_categories | 193 |
| opportunity_courses | 193 |
| opportunity_leads | 1 |
| opportunity_legacy_definitions | 44 |
| opportunity_masters | 0 |
| opportunity_orders | 0 |
| opportunity_outbox | 0 |
| opportunity_page_categories | 1 |
| opportunity_pages | 19 |
| opportunity_payment_events | 0 |
| opportunity_rate_limits | 1 |
| opportunity_sessions | 1 |
| opportunity_settings | 11 |
| opportunity_testimonials | 0 |
| opportunity_user_tokens | 0 |
| opportunity_users | 6 |

Nenhum relacionamento órfão. Contagens de carrinhos/sessões podem mudar na navegação local. Cinco usuários de origem inativos; uma conta administrativa autorizada adicional.

## Complemento: formulários, agenda e conciliação

| Origem / responsabilidade | Tabela própria | Registros migrados |
|---|---|---|
| wp_fluentform_forms / definições | opportunity_forms | 5, inativos |
| Submissões Fluent | opportunity_form_submissions | 0 |
| wp_fcal_calendar_events + disponibilidade | opportunity_booking_events | 1, inativo |
| Reservas FluentBooking | opportunity_bookings | 0 |
| Evidência de conciliação administrativa | opportunity_integration_audit | 0 |

Total atual: 25 tabelas. Submissões/reservas/auditoria de teste existem somente nos bancos isolados. IDs de formulário/evento originais são chaves únicas; horários serializados PHP foram normalizados para listas JSON sem alterar os intervalos. Atualizações com backup; nenhuma exclusão.
