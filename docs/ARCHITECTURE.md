# Offline feed processing / Processamento local de feeds

## English

The two commands share a single reader. `prime_feed` can also run on its own with the included license. Keep both directories together when using `prime_core`.

1. **File selection.** Both CLIs use `prime_feed/cli.py`. They accept regular local files ending in `.xml`, `.rss` or `.atom` (case insensitive). They reject a symlink at the final path and components starting with `.env`. Use a trusted directory. These checks do not isolate the process or inspect the sensitivity of the contents.
2. **Structure.** `prime_feed/snapshots.py` accepts up to 1,000,000 bytes and 100 entries per file. The reader accepts UTF-8 with an optional BOM and rejects DTDs, entity declarations, unsupported encodings and misplaced records. RSS 2.0 requires one direct channel. Atom entries must use the Atom namespace. Empty feeds with supported structure are valid.
3. **Coverage.** `prime_core/core.py` counts files that parsed, even when individual records are invalid. Each valid URL contributes once across the batch. A transient set of URL digests supports deduplication between calls. Source IDs passed to the Python API appear in the report. Use neutral labels. The CLI generates these labels automatically.
4. **Comparison.** `prime_feed/changes.py` compares exact decoded URLs and full trimmed titles. Invalid items or conflicting titles make a comparison ambiguous. When either side is unusable, both result fields are null. [Worked example](../prime_feed/README.md).

The XML reader returns titles and URLs to its caller in memory. Command output omits those fields. No database, remote requests or background collection are involved.

### Batch measurement

The CLI reads and decodes one complete file at a time. XML events maintain a path stack and build a tree only for the current item or entry. The reader retains the extracted fields until the document closes. Truncated XML therefore cannot contribute partial counts. The scan keeps per-file summaries and one digest per distinct valid URL. Calling `collect_snapshots` with a dictionary still leaves the caller's input buffers in memory.

Run `python -B tools/measure_scan.py` from the repository root. To compare versions, copy the [same script](../tools/measure_scan.py) into `tools/` in a separate checkout of [the baseline](https://github.com/brunolobianco10-web/prime-core-distribution/tree/a96e27cb468b47a91c7f62f3bad81635ecba2797). It creates 1, 5, 10 and 20-file batches from synthetic RSS files of 100 items each, padded with spaces to 1,000,000 bytes. It checks counts on every run and reports medians of five measurements after a warm-up. File generation is outside the measurement.

| 20 files, CPython 3.12.16 | Previous peak | New peak | Previous time | New time |
| --- | ---: | ---: | ---: | ---: |
| Same 100 URLs in every file | 20.150 MiB | 1.978 MiB | 61.8 ms | 82.6 ms |
| 2,000 distinct URLs | 20.487 MiB | 2.321 MiB | 78.7 ms | 102.5 ms |

These local runs traded more time for a smaller working set. `tracemalloc` measures peak traced Python allocations. Total process memory, untraced native allocations and startup costs are outside this measurement. Timings include tracing overhead. Results depend on Python, hardware and input shape. Real files with large records, deep nesting or more unique links may have different costs.

## Português brasileiro

Os dois programas usam o mesmo leitor. O pacote `prime_feed` também funciona sozinho com a licença incluída. Para usar `prime_core`, mantenha as duas pastas juntas.

1. **Seleção de arquivos.** As duas interfaces usam `prime_feed/cli.py`. Aceitam arquivos locais regulares com extensão `.xml`, `.rss` ou `.atom`, inclusive em maiúsculas. Recusam links simbólicos no último componente do caminho e componentes que comecem por `.env`. Use um diretório confiável. As verificações não isolam o processo nem identificam o grau de sigilo dos dados.
2. **Estrutura.** `prime_feed/snapshots.py` aceita até 1.000.000 de bytes e 100 itens por arquivo. O leitor aceita UTF-8 com BOM opcional e rejeita DTDs, declarações de entidades, codificações incompatíveis e registros fora de posição. O RSS 2.0 exige um único canal diretamente sob a raiz. As entradas Atom devem usar o espaço de nomes Atom. Um feed vazio com estrutura aceita é válido.
3. **Cobertura.** `prime_core/core.py` conta os arquivos lidos mesmo quando há itens inválidos. Um endereço válido conta uma vez no lote. Um conjunto de hashes em memória permite identificar repetições entre chamadas. Os identificadores fornecidos à API Python aparecem no relatório. Use rótulos neutros. A interface de linha de comando os gera automaticamente.
4. **Comparação.** `prime_feed/changes.py` compara os endereços decodificados exatos e títulos completos sem espaços nas extremidades. Itens inválidos ou títulos conflitantes tornam a comparação ambígua. Se um dos arquivos for inutilizável, os campos de mudanças e posições retornam nulos. [Exemplo comentado](../prime_feed/README.pt-BR.md).

O leitor XML entrega títulos e endereços em memória à função que o chamou. A saída dos comandos omite esses campos. A aplicação dispensa banco de dados, requisições externas e coleta em segundo plano.

### Teste em lote

O comando lê e decodifica um arquivo inteiro por vez. A cada evento do XML, o leitor acompanha a hierarquia de elementos e monta a árvore apenas do registro atual. Os campos extraídos aguardam o fechamento do documento. Assim, um XML truncado não gera contagens parciais. A varredura mantém um resumo por arquivo e um hash por endereço válido distinto. Ao chamar `collect_snapshots` com um dicionário, os arquivos fornecidos pelo chamador continuam na memória.

Execute `python -B tools/measure_scan.py` na raiz. Para comparar as versões, copie o [mesmo script](../tools/measure_scan.py) para a pasta `tools/` de uma cópia separada da [versão anterior](https://github.com/brunolobianco10-web/prime-core-distribution/tree/a96e27cb468b47a91c7f62f3bad81635ecba2797). O teste usa lotes de 1, 5, 10 e 20 arquivos RSS fictícios com 100 itens cada e espaços no final até completar 1.000.000 de bytes. Confere as contagens a cada execução e informa a mediana de cinco medições após aquecimento. A criação dos arquivos fica fora da medição.

| 20 arquivos, CPython 3.12.16 | Pico anterior | Pico atual | Tempo anterior | Tempo atual |
| --- | ---: | ---: | ---: | ---: |
| Mesmos 100 endereços por arquivo | 20,150 MiB | 1,978 MiB | 61,8 ms | 82,6 ms |
| 2.000 endereços distintos | 20,487 MiB | 2,321 MiB | 78,7 ms | 102,5 ms |

Nessas medições locais, o consumo de memória caiu e a execução demorou mais. O `tracemalloc` mede o pico de alocações rastreadas pelo Python. A memória total do processo, alocações nativas sem rastreamento e a inicialização do Python ficam fora da medição. O tempo inclui o custo do rastreamento. Os resultados variam com o computador, a versão do Python e a estrutura da entrada. Registros extensos, muitos níveis no XML e mais endereços distintos podem mudar o custo.

## Radar Fiscal

[Walkthrough](RADAR.md) · [Guia em português](RADAR.pt-BR.md)

The reader projects each XML entry into dated observations. The scanner and comparator keep the original title and URL projection. Only Radar persists data. A batch keeps the parsed observations from up to 20 files, at most 16,000 field observations. It drops raw XML before reading the next file. A SQLite write transaction serializes updates and compares the candidate dates before and after the entire batch. An index on contest, field, descending revision and date supports that lookup. A changed link cannot split a contest because the operator supplies its stable ID.

A primary key orders observations by contest, revision, field, date, source, file digest and position. Replay groups adjacent rows first by revision and field and then by date. Multiple dates at the same revision remain visible. Replaying a contest takes one pass over its ordered rows. Full history retains all events and evidence. Current-only output keeps the latest event and its evidence per field plus the active group. The database grows as new evidence arrives. Preserve the input files and use a fresh database to rebuild from a corrected set.

O leitor extrai observações datadas de cada registro XML. A varredura e a comparação originais continuam usando título e endereço. Apenas o Radar persiste dados. Um lote retém as observações de até 20 arquivos, no máximo 16.000 campos datados. O programa libera o XML bruto antes de ler o próximo arquivo. Uma transação SQLite serializa as gravações e compara datas candidatas antes e depois do lote inteiro. A consulta usa um índice por concurso, etapa, revisão decrescente e data. O identificador fornecido mantém a continuidade quando o endereço muda.

A chave primária ordena os registros por concurso, revisão, etapa, data, fonte, resumo do arquivo e posição. Uma única passagem pelas linhas ordenadas reúne as evidências de cada data por revisão e etapa. Datas divergentes continuam visíveis. O histórico completo retém todos os eventos e evidências. A consulta de estado atual guarda o último evento de cada etapa com suas evidências e o grupo em processamento. O banco cresce com as evidências. Preserve os arquivos originais e use uma base nova para reconstruir o histórico a partir de dados corrigidos.
