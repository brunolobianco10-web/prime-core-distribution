# Offline feed processing / Processamento local de feeds

## English

The two commands share a single reader. `prime_feed` can also run on its own with the included license. Keep both directories together when using `prime_core`.

1. **File selection.** Both CLIs use `prime_feed/cli.py`. They accept regular local files ending in `.xml`, `.rss` or `.atom` (case insensitive). They reject a symlink at the final path and components starting with `.env`. Use a trusted directory. These checks do not isolate the process or inspect the sensitivity of the contents.
2. **Structure.** `prime_feed/snapshots.py` accepts up to 1,000,000 bytes and 100 entries per file. The reader accepts UTF-8 with an optional BOM and rejects DTDs, entity declarations, unsupported encodings and misplaced records. RSS 2.0 requires one direct channel. Atom entries must use the Atom namespace. Empty feeds with supported structure are valid.
3. **Coverage.** `prime_core/core.py` counts files that parsed, even when individual records are invalid. Each valid URL contributes once across the batch. A transient set of URL digests supports deduplication between calls. Source IDs passed to the Python API appear in the report. Use neutral labels. The CLI generates these labels automatically.
4. **Comparison.** `prime_feed/changes.py` compares exact decoded URLs and full trimmed titles. Invalid items or conflicting titles make a comparison ambiguous. When either side is unusable, both result fields are null. [Worked example](../prime_feed/README.md).

The XML reader returns titles and URLs to its caller in memory. Command output omits those fields. No database, remote requests or background collection are involved.

## Português brasileiro

Os dois programas usam o mesmo leitor. O pacote `prime_feed` também funciona sozinho com a licença incluída. Para usar `prime_core`, mantenha as duas pastas juntas.

1. **Seleção de arquivos.** As duas interfaces usam `prime_feed/cli.py`. Aceitam arquivos locais regulares com extensão `.xml`, `.rss` ou `.atom`, inclusive em maiúsculas. Recusam links simbólicos no último componente do caminho e componentes que comecem por `.env`. Use um diretório confiável. As verificações não isolam o processo nem identificam o grau de sigilo dos dados.
2. **Estrutura.** `prime_feed/snapshots.py` aceita até 1.000.000 de bytes e 100 itens por arquivo. O leitor aceita UTF-8 com BOM opcional e rejeita DTDs, declarações de entidades, codificações incompatíveis e registros fora de posição. O RSS 2.0 exige um único canal diretamente sob a raiz. As entradas Atom devem usar o espaço de nomes Atom. Um feed vazio com estrutura aceita é válido.
3. **Cobertura.** `prime_core/core.py` conta os arquivos lidos mesmo quando há itens inválidos. Um endereço válido conta uma vez no lote. Um conjunto de hashes em memória permite identificar repetições entre chamadas. Os identificadores fornecidos à API Python aparecem no relatório. Use rótulos neutros. A interface de linha de comando os gera automaticamente.
4. **Comparação.** `prime_feed/changes.py` compara os endereços decodificados exatos e títulos completos sem espaços nas extremidades. Itens inválidos ou títulos conflitantes tornam a comparação ambígua. Se um dos arquivos for inutilizável, os campos de mudanças e posições retornam nulos. [Exemplo comentado](../prime_feed/README.pt-BR.md).

O leitor XML entrega títulos e endereços em memória à função que o chamou. A saída dos comandos omite esses campos. A aplicação dispensa banco de dados, requisições externas e coleta em segundo plano.
