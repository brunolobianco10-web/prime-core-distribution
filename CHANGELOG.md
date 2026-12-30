# Changelog / Histórico

## Unreleased / Em desenvolvimento

Added [PRIME Feed](prime_feed/README.md), a standalone offline tool to inspect a local feed and compare two RSS or Atom snapshots. Includes synthetic examples and tests for conflicting links, failed reads and operation without `prime_core`. The existing evaluation and coverage commands are unchanged.

Adicionado o [PRIME Feed](prime_feed/README.pt-BR.md), aplicativo independente para inspecionar um feed local e comparar dois arquivos RSS ou Atom sem conexão. Inclui exemplos fictícios e testes de links ambíguos, falhas de leitura e execução sem `prime_core`. Os comandos existentes de avaliação e cobertura permanecem inalterados.

## RC2 — release readiness / preparação do lançamento

Harmonized bilingual release-candidate documentation, responsible disclosure and contribution gates. No application, test or license changes. This entry does not certify that repository security settings are enabled or that a public release has occurred.

Harmonização dos documentos bilíngues da versão candidata, divulgação responsável e controles de contribuição. Sem alterações na aplicação, testes ou licença. Este registro não certifica que as configurações de segurança foram habilitadas ou que houve lançamento público.

## 2.0.0rc2 — private review / revisão privada

Corrected RSS version and channel-count checks, rejected misplaced items and unsupported declared XML encodings, tightened URL syntax, and added regression tests for malformed structures, valid empty feeds, UTF-8/BOM, safe diagnostics and partial/total failure. The offline scope and human-review gate remain unchanged. The selected Open Core software and documentation are licensed under MIT; copyright attribution was corrected to Bruno da Silva Lo Bianco (2026). At that stage, this consolidated candidate was private and had not been authorized for public release.

Corrigida validação de versão e quantidade de canais RSS, rejeitados itens fora do canal e declarações XML incompatíveis, reforçada sintaxe de URL e adicionados testes de regressão para estruturas inválidas, fontes vazias válidas, UTF-8/BOM, diagnósticos seguros e falha parcial/total. O escopo offline e a revisão humana permanecem inalterados. O software e a documentação selecionados do Open Core são licenciados sob MIT; a atribuição de direitos autorais foi corrigida para Bruno da Silva Lo Bianco (2026). Naquela etapa, o candidato consolidado estava privado e sem autorização de lançamento público.

## 2.0.0rc1 — review only / somente revisão

New standalone, offline core; synthetic bilingual evaluation examples; literal evidence checks; bounded snapshot parser; deduplication; source health exit codes; bilingual documentation; unit tests and read-only CI draft. No production integration, public release or model-provider implementation is claimed.

Novo núcleo independente e offline; exemplos sintéticos bilíngues; checagem literal de evidências; parser limitado; deduplicação; códigos de saída de saúde; documentação bilíngue; testes e proposta de CI somente leitura. Não implica integração com produção, lançamento público ou implementação de provedores de modelos.
