# Offline CLI quickstart / Guia rápido offline

From the repository root, use Python 3.11–3.13. All files below are original synthetic examples already in this repository. No network, model APIs, credentials or external dependencies are needed.

Na raiz do repositório, utilize Python 3.11–3.13. Todos os arquivos abaixo são exemplos sintéticos originais já existentes no repositório. Não há necessidade de rede, APIs de modelos, credenciais ou dependências externas.

## Commands / Comandos

```bash
python -m unittest discover -s tests -v
python -m prime_core evaluate examples/case_en.json
python -m prime_core evaluate examples/case_ptbr.json
python -m prime_core scan examples/feed_ok.xml
python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml
python -m prime_core scan examples/feed_bad.xml
```

Check the exit code immediately after each command: `echo $?` (Bash) or `$LASTEXITCODE` (PowerShell).

Confira o código de saída imediatamente após cada comando: `echo $?` (Bash) ou `$LASTEXITCODE` (PowerShell).

## Expected selected JSON fields / Campos JSON esperados (recorte)

These are representative subsets, not complete output or independent factual validation. / São recortes representativos, não a saída completa nem validação factual independente.

Both evaluation examples return code 0, with two claims and one literal match. The English case has an unmatched quote; the Portuguese case has a claim without supplied evidence. / Os dois exemplos de avaliação retornam código 0, com duas alegações e uma correspondência literal. O inglês contém trecho não localizado; o português contém alegação sem evidência fornecida.

```json
{
  "claim_count": 2,
  "claims_with_all_quotes_matched": 1,
  "literal_match_rate": 0.5,
  "factual_truth_verified": false,
  "human_review_required": true,
  "model_calls": 0,
  "external_actions": 0
}
```

| Scan / Coleta | Status | Exit / Saída | Sources OK / Fontes OK |
|---|---|---:|---:|
| feed_ok.xml | healthy | 0 | 1/1 |
| feed_ok.xml + feed_bad.xml | partial_error | 2 | 1/2 |
| feed_bad.xml | all_sources_failed | 3 | 0/1 |

For either scan containing the valid sample, the count subset is:

Para ambas as coletas que incluem o exemplo válido, as contagens são:

```json
{"received": 3, "new": 2, "duplicate": 1, "invalid": 0}
```

With only the invalid sample all four counts are zero. Exit 2 can also mean invalid CLI input (for example, a missing evaluation file). A structurally valid empty feed or a feed containing invalid records can still be healthy: health measures parsing success, not completeness, factual accuracy, or URL reachability. Oversized/unreadable local files are treated as unavailable by the CLI; direct snapshot parsing has its own size error.

Com apenas a amostra inválida, as quatro contagens são zero. O código 2 também pode indicar entrada inválida da CLI (por exemplo, arquivo de avaliação ausente). Um feed vazio estruturalmente válido ou com registros inválidos ainda pode ser saudável: saúde mede sucesso do processamento, não completude, precisão factual ou acesso a URLs. Arquivos locais excessivos ou ilegíveis são tratados como indisponíveis pela CLI; o parser direto possui erro específico de tamanho.

**Human review remains mandatory.** Literal quotation presence is not entailment, and exit 0 is not approval or certification. / **A revisão humana permanece obrigatória.** A presença literal de um trecho não comprova inferência; saída 0 não implica aprovação ou certificação.

See / Consulte: [architecture](ARCHITECTURE.md) · [rubric](RUBRIC.md) · [security](../SECURITY.md).
