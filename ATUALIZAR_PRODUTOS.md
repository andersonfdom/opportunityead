# Produtos e preço único de R$ 700,00

O script `update_products.py` aplica a revisão solicitada no banco configurado pelo backend:

- Troca “curso/cursos” por “produto/produtos” nos textos do catálogo, páginas, categorias e menu, preservando singular, plural e maiúsculas.
- Define `price` e `regular_price` de **todos** os produtos existentes como `700.00`, inclusive rascunhos, mantendo seus estados de publicação.
- Atualiza os preços escritos nos cards de planos para R$ 700,00, preservando a periodicidade anual quando já indicada. Remove os exemplos antigos de parcelas; as condições disponíveis são apresentadas no checkout.
- Preserva URLs, imagens, identificadores, pedidos anteriores e valores de investimento em representação/franquia.

## Executar no DirectAdmin

1. Envie `update_products.py` para a raiz do backend, ao lado de `app_entry.py` e da pasta `app`.
2. Confirme que o aplicativo usa o mesmo `OPPORTUNITY_ENV_FILE` e `BACKUP_DIR` do backend.
3. Em **Executar script python**, execute `update_products.py` para simular. Nenhuma alteração é gravada nessa etapa.
4. Execute `update_products.py --apply` para aplicar. Antes da gravação, o script salva os valores anteriores e novos em `BACKUP_DIR/<data>-products-700/changes.json`. Toda a atualização ocorre em uma transação.
5. Se aparecer “Tudo já está atualizado”, este banco já recebeu a alteração. Repetir o comando não duplica dados.
6. Publique o frontend atualizado em `public_html` e recarregue com Ctrl + F5. Confira os destaques, catálogo, página do produto e carrinho: valor unitário de **R$ 700,00**.

O script atua nos registros existentes. Alterações futuras de preços feitas pelo administrador ou por importações continuam usando os mecanismos normais do sistema.
