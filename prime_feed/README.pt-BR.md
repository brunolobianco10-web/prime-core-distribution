# PRIME Feed

[English](README.md) · [Licença MIT](LICENSE)

Compare duas cópias locais de um feed de publicações. Uma biblioteca anunciou três eventos na segunda-feira e três na terça. O que mudou? A [primeira versão](examples/before.xml) e a [segunda](examples/after.xml) têm o mesmo total, mas um evento entrou, outro saiu da lista e um título mudou.

## Teste sem conexão

Use Python 3.11 ou superior a partir do diretório que contém `prime_feed/`. Você pode copiar apenas essa pasta com os exemplos, os testes e a licença. Não é preciso instalar pacotes.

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

## Regras da comparação

- Use duas cópias **da mesma fonte**, a mais antiga primeiro. O aplicativo não acessa os links, verifica a origem, deduz datas ou confirma cancelamentos.
- Cada entrada precisa de um único título com texto e sem elementos internos e de um link HTTPS. No Atom, vale o link alternativo, inclusive quando `rel` é omitido. Múltiplos links alternativos tornam a entrada ambígua. A verificação exige um host com pelo menos dois segmentos sem partes vazias, até 2.048 caracteres, ausência de credenciais e porta omitida ou 443.
- O programa compara o endereço exato após decodificar o XML e remover espaços nas extremidades. Uma troca de caminho ou parâmetro pode aparecer como saída e entrada. Repetições idênticas contam uma vez. Dois títulos para o mesmo endereço no mesmo arquivo impedem a comparação. Apenas o endereço e o título determinam as mudanças.
- Use UTF-8 e RSS 2.0 com um único canal diretamente sob a raiz e itens diretamente sob o canal, ou Atom com entradas diretas no espaço de nomes Atom. Cada arquivo pode ter até 1.000.000 de bytes e 100 entradas. O leitor rejeita DTDs e declarações de entidades. A validação cobre parte dos formatos. Um feed vazio com estrutura aceita é válido.
- O JSON traz contagens, posições e códigos de diagnóstico. Omite títulos, endereços e caminhos de arquivos. Use apenas dados fictícios. Os dois comandos aceitam arquivos locais regulares com extensão `.xml`, `.rss` ou `.atom`. Mantenha credenciais, dados pessoais e material confidencial fora dos arquivos.

## Códigos de saída

O código `0` indica sucesso. Se um arquivo falhar, `diff` retorna `2` (`partial_error`). Se ambos falharem, retorna `3` (`all_sources_failed`). Nos dois casos, `changes` e `positions` ficam em `null`. O comando `inspect` retorna `3` para um arquivo inutilizável. A interface usa `snapshot_unavailable` para arquivos ausentes, ilegíveis ou grandes demais.

O PRIME Feed adapta o leitor público de RSS e Atom do PRIME CORE Open. Funciona de forma independente e tem regras próprias de comparação. O desenvolvimento teve assistência de IA. Todos os exemplos são fictícios.
