# Changelog / Histórico

## 3.0.0.dev0 · Unreleased / Em desenvolvimento

- [Radar Fiscal](docs/RADAR.md) adds opt-in local SQLite history for structured synthetic calendars, per-field conflicts, replay-safe alerts and an offline HTML view. Existing commands keep their original comparison rules.
- O [Radar Fiscal](docs/RADAR.pt-BR.md) acrescenta histórico local opcional em SQLite para calendários fictícios estruturados, conflitos por etapa, alertas sem repetição ao reimportar e visualização HTML. Os outros comandos mantêm as regras de comparação.

**Breaking change.** This distribution now focuses on offline RSS and Atom processing. The earlier AI response evaluation workflow, its `evaluate` command, JSON case reader, samples and rubric were retired. The [2.0.0rc2 source tree](https://github.com/brunolobianco10-web/prime-core-distribution/tree/e1d8bc1b591b6be601bf2eb251287e66fb6737d7) remains in Git history. There is no replacement for evaluating responses in this version.

- The scanner reads one file at a time. The shared reader builds one record at a time and rejects stray container text and miscapitalized records. Some previously accepted files will now fail instead of reporting a misleading empty feed.
- Keep `python -m prime_core scan` for coverage. Copy both packages when updating. Reports omit the former `human_review_required`, `model_calls` and `external_actions` fields. Parsed titles are no longer truncated.
- Use `python -m prime_feed inspect` and `diff` to locate ambiguous entries or compare snapshots. This incorporates the feed work from #11 and the relevant boundary tests from #10 with a shared, stricter reader. Misplaced records fail parsing. Multiple titles or competing alternate links make an item invalid.
- The commands accept regular local XML, RSS and Atom files and avoid echoing rejected arguments. Check [input limits](docs/ARCHITECTURE.md) before upgrading.

**Mudança incompatível.** A distribuição agora se dedica ao processamento local de RSS e Atom. Foram retirados o fluxo de avaliação de respostas de IA, o comando `evaluate`, o leitor de casos JSON, os exemplos e a rubrica correspondentes. A [versão 2.0.0rc2](https://github.com/brunolobianco10-web/prime-core-distribution/tree/e1d8bc1b591b6be601bf2eb251287e66fb6737d7) permanece no histórico do Git. Esta versão não oferece substituto para avaliar respostas.

- A varredura agora lê um arquivo por vez. O leitor compartilhado monta um registro por vez e rejeita texto solto no contêiner e nomes de registros com capitalização incorreta. Alguns arquivos antes aceitos passarão a indicar erro de leitura, evitando falsos resultados vazios.
- Continue usando `python -m prime_core scan` para medir a cobertura. Mantenha os dois pacotes ao atualizar. Saíram do relatório os campos `human_review_required`, `model_calls` e `external_actions`. O leitor preserva os títulos completos.
- Use `python -m prime_feed inspect` e `diff` para localizar ambiguidades e comparar arquivos. A mudança incorpora o trabalho de feeds da proposta #11 e os testes de limites pertinentes da #10 com um leitor compartilhado mais rigoroso. Registros fora de lugar impedem a leitura. Títulos múltiplos ou links alternativos concorrentes invalidam o item.
- Os comandos aceitam arquivos locais regulares XML, RSS e Atom e omitem os argumentos rejeitados nas mensagens de erro. Consulte os [limites de entrada](docs/ARCHITECTURE.md) antes da atualização.

## RC2 — release readiness / preparação do lançamento

Harmonized bilingual release-candidate documentation, responsible disclosure and contribution gates. No application, test or license changes. This entry does not certify that repository security settings are enabled or that a public release has occurred.

Harmonização dos documentos bilíngues da versão candidata, divulgação responsável e controles de contribuição. Sem alterações na aplicação, testes ou licença. Este registro não certifica que as configurações de segurança foram habilitadas ou que houve lançamento público.

## 2.0.0rc2 — private review / revisão privada

Corrected RSS version and channel-count checks, rejected misplaced items and unsupported declared XML encodings, tightened URL syntax, and added regression tests for malformed structures, valid empty feeds, UTF-8/BOM, safe diagnostics and partial/total failure. The offline scope and human-review gate remain unchanged. The selected Open Core software and documentation are licensed under MIT; copyright attribution was corrected to Bruno da Silva Lo Bianco (2026). At that stage, this consolidated candidate was private and had not been authorized for public release.

Corrigida validação de versão e quantidade de canais RSS, rejeitados itens fora do canal e declarações XML incompatíveis, reforçada sintaxe de URL e adicionados testes de regressão para estruturas inválidas, fontes vazias válidas, UTF-8/BOM, diagnósticos seguros e falha parcial/total. O escopo offline e a revisão humana permanecem inalterados. O software e a documentação selecionados do Open Core são licenciados sob MIT; a atribuição de direitos autorais foi corrigida para Bruno da Silva Lo Bianco (2026). Naquela etapa, o candidato consolidado estava privado e sem autorização de lançamento público.

## 2.0.0rc1 — review only / somente revisão

New standalone, offline core; synthetic bilingual evaluation examples; literal evidence checks; bounded snapshot parser; deduplication; source health exit codes; bilingual documentation; unit tests and read-only CI draft. No production integration, public release or model-provider implementation is claimed.

Novo núcleo independente e offline; exemplos sintéticos bilíngues; checagem literal de evidências; parser limitado; deduplicação; códigos de saída de saúde; documentação bilíngue; testes e proposta de CI somente leitura. Não implica integração com produção, lançamento público ou implementação de provedores de modelos.
