# PRIME Feed

[English](README.md) · [Licença MIT](LICENSE)

Compare duas cópias locais de um feed de publicações. Uma biblioteca anunciou três eventos na segunda-feira e três na terça. O que mudou? A [primeira versão](examples/before.xml) e a [segunda](examples/after.xml) têm o mesmo total, mas um evento entrou, outro saiu da lista e um título mudou.

## Teste sem conexão

Use Python 3.11 ou superior a partir do diretório que contém `prime_feed/`. A ferramenta e os testes usam apenas a biblioteca padrão do Python. A pasta funciona de forma independente de `prime_core/`. Se você a redistribuir, inclua a [licença MIT](LICENSE) com os avisos de direitos autorais e de permissão.

```bash
python -m prime_feed inspect prime_feed/examples/before.xml
python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml
python -m unittest discover -s prime_feed/tests -v
```

O primeiro comando aponta entradas inválidas, duplicatas e títulos conflitantes. O segundo compara os arquivos na ordem informada. A tabela interpreta o relatório JSON do exemplo. A contagem das posições começa em 1.

| Resultado | Onde conferir | O que mudou |
|---|---|---|
| `added` | Arquivo novo, posição 2 | Entrou o Clube de poesia. |
| `missing` | Arquivo anterior, posição 3 | A Feira do livro saiu da lista. O feed pode ter reduzido o período que exibe. |
| `retitled` | Posição 1 → posição 3 | O título da leitura mudou de sábado para domingo. Confira a data no aviso original. |
| `unchanged` | Total de 1 | A Oficina de escrita mudou de posição e manteve título e endereço. |

## Confira o resultado antes de tomar uma decisão

- **A data mudou?** Se a mudança de sábado para domingo constar apenas na descrição do evento, ele ainda contará como `unchanged`. Consulte o aviso para conferir detalhes além do título e do endereço.
- **Todos os itens sumiram?** Um feed vazio com estrutura válida pode gerar `healthy` e marcar cada endereço distinto como `missing`. Confira a fonte e o período de publicação. Um arquivo de zero bytes causa erro de leitura e impede a comparação.
- **A exportação falhou?** Um texto como `Export failed` diretamente em `rss`, `channel` ou `feed` do Atom pode parecer uma lista vazia. O leitor rejeita esse texto, registros escapados nesses níveis e elementos `item` ou `entry` fora de posição ou com capitalização incorreta, inclusive em extensões. Confira os códigos `unexpected_record_structure` e `misplaced_rss_item`. Textos em metadados como o título do feed são permitidos. Mesmo uma exportação vazia com estrutura válida pode estar incompleta.
- **Onde está a mudança?** As posições correspondem às entradas originais, a partir de 1. Repetições idênticas mantêm a primeira posição. Inverta os arquivos do exemplo e a entrada 2 de `after.xml` passará a constar como `missing`, enquanto a entrada 3 de `before.xml` passará a constar como `added`.

## Regras da comparação

- Use duas cópias **da mesma fonte**, a mais antiga primeiro. O aplicativo não acessa os links, verifica a origem, deduz datas ou confirma cancelamentos.
- Cada entrada precisa de um único título com texto e sem elementos internos e de um link HTTPS. No Atom, vale o link alternativo, inclusive quando `rel` é omitido. Múltiplos links alternativos tornam a entrada ambígua. A verificação exige um host com pelo menos dois segmentos sem partes vazias, até 2.048 caracteres, ausência de credenciais e porta omitida ou 443.
- O programa compara o endereço exato após decodificar o XML e remover espaços nas extremidades. Uma troca de caminho ou parâmetro pode aparecer como saída e entrada. Repetições idênticas contam uma vez. Dois títulos para o mesmo endereço no mesmo arquivo impedem a comparação. Apenas o endereço e o título determinam as mudanças.
- Use UTF-8 e RSS 2.0 com um único canal diretamente sob a raiz e itens diretamente sob o canal, ou Atom com entradas diretas no espaço de nomes Atom. Cada arquivo pode ter até 1.000.000 de bytes e 100 entradas. A validação cobre parte dos formatos. Por precaução, a ferramenta rejeita os marcadores `<!DOCTYPE` e `<!ENTITY` mesmo em comentários XML. Nesse caso, o relatório exibe `xml_declaration_forbidden`.
- O JSON traz contagens, posições e códigos de diagnóstico. Omite títulos, endereços e caminhos de arquivos. Use apenas dados fictícios. Os dois comandos aceitam arquivos locais regulares com extensão `.xml`, `.rss` ou `.atom`. Mantenha credenciais, dados pessoais e material confidencial fora dos arquivos.

## Códigos de saída

O código `0` indica sucesso. Se um arquivo falhar, `diff` retorna `2` (`partial_error`). Se ambos falharem, retorna `3` (`all_sources_failed`). Nos dois casos, `changes` e `positions` ficam em `null`. O comando `inspect` retorna `3` para um arquivo inutilizável. A interface usa `snapshot_unavailable` para arquivos ausentes, ilegíveis ou grandes demais.

O PRIME Feed adapta o leitor público de RSS e Atom do PRIME CORE Open. Funciona de forma independente e tem regras próprias de comparação. O desenvolvimento teve assistência de IA. Todos os exemplos são fictícios.
