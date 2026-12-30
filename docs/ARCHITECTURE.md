# Architecture / Arquitetura — Open Core

## Public candidate / Candidato público

```mermaid
flowchart TD
  A[Synthetic local inputs / Entradas sintéticas] --> B[Bounded parsing / Leitura limitada]
  B --> C[Evidence checks / Verificação literal]
  B --> D[Source health and dedup / Saúde e duplicação]
  C --> E[Structured report / Relatório estruturado]
  D --> E
  E --> F[Human review / Revisão humana]
```

The modules are deterministic functions, not independent LLM agents. The application has no network client or provider SDK. Local inputs are untrusted data, not instructions. Outputs omit original quoted passages and source contents; the evaluation result retains identifiers and check status only. The snapshot collector returns a transient set of hashes for deduplication, not a persisted profile.

Os módulos são funções determinísticas, não agentes LLM independentes. A aplicação não possui cliente de rede nem SDK de provedor. Entradas são dados não confiáveis, não instruções. Saídas não reproduzem trechos nem conteúdo original das fontes; conservam IDs e estados de verificação. O coletor retorna um conjunto temporário de hashes, sem perfil persistente.

## Private boundary / Fronteira privada

A separately maintained private instance may use reviewed public code. Never synchronize operational memory, real reports, candidate information, credentials, raw third-party data, strategy, or the private Git history into the public repository. Use independent history, a reviewed file allowlist and synthetic fixtures. Any one-way transfer from private to public requires review of rights and data.

Uma instância privada separada pode utilizar código público revisado. Nunca sincronizar memória operacional, relatórios reais, dados de candidatos, credenciais, material bruto de terceiros, estratégia ou histórico Git privado com o repositório público. Usar histórico independente, lista positiva de arquivos revisados e fixtures sintéticas. Transferências do privado ao público exigem revisão de direitos e dados.

## Health semantics / Semântica de saúde

| Status | Exit | Meaning / Significado |
|---|---:|---|
| healthy | 0 | All configured snapshots parsed / Todas as fontes locais processadas |
| partial_error | 2 | Some parsed, others failed / Cobertura parcial |
| all_sources_failed | 3 | None parsed / Nenhuma processada |

Regression success is independent from source availability and task quality. The scanner does not verify job eligibility, truth, URL reachability or source completeness. It processes only RSS 2.0 and Atom in UTF-8 and refuses oversized inputs or more than 100 records per source. IDs and count statistics are not a privacy guarantee; use synthetic data.

Sucesso de regressão é independente da disponibilidade e da qualidade. O coletor não verifica elegibilidade, veracidade, acesso a URLs ou completude. Processa apenas RSS 2.0/Atom UTF-8, recusa entradas excessivas e mais de 100 registros por fonte. IDs e contagens não garantem privacidade; use dados sintéticos.

## RC2 structural validation / Validação estrutural RC2

The scanner decodes UTF-8 (optional BOM) before parsing and rejects an XML declaration specifying another encoding. RSS requires version 2.0 and exactly one direct channel; direct root-level items are rejected. Atom keeps its namespace-based parsing. A valid empty snapshot is not a source failure. Validation is a deliberately limited structural profile, not a complete RSS/Atom schema or a guarantee of source accuracy. Structural failures use fixed error codes and contribute to partial/total failure counts.

O coletor decodifica UTF-8 (BOM opcional) e rejeita declaração XML com outra codificação. RSS exige versão 2.0 e exatamente um canal direto; itens diretamente na raiz são rejeitados. Atom mantém o processamento pelo namespace. Snapshot válido e vazio não é falha de fonte. Trata-se de perfil estrutural limitado, não validação completa do esquema RSS/Atom nem garantia de precisão. Falhas estruturais usam códigos fixos e entram nas contagens de falha parcial ou total.

## PRIME Feed

[PRIME Feed](../prime_feed/README.md) compares snapshots of a single publication. Its reader adapts the public scanner's validation rules. It requires unambiguous titles and links and keeps the complete title for comparisons. The scanner in `prime_core` retains its original behavior for source coverage. Neither package imports the other.

`snapshots.py` reads bounded XML. `changes.py` indexes the first occurrence of each URL and compares the two indexes in input order. The CLI emits only counts, positions and diagnostics. A failed input or a conflicting title suppresses the comparison. Integration tests run PRIME Feed in a separate process with only its own folder present.

O [PRIME Feed](../prime_feed/README.pt-BR.md) compara duas versões de uma publicação. O leitor adapta as regras de validação do coletor público. Exige títulos e links sem ambiguidade e compara o título completo. O coletor de `prime_core` mantém o comportamento original na análise de cobertura. Os pacotes não importam um ao outro.

`snapshots.py` faz a leitura do XML com limites. `changes.py` indexa a primeira ocorrência de cada endereço e compara os índices na ordem de entrada. A interface emite apenas contagens, posições e diagnósticos. Se houver falha de leitura ou títulos conflitantes, o programa suspende a comparação. Os testes de integração verificam a execução isolada do PRIME Feed.
