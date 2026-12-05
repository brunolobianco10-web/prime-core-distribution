# Contributing / Contribuindo

**Workflow for private review; not yet open to public contributions. / Fluxo para revisão privada; contribuições públicas ainda fechadas.**

## English
Discuss an issue first (security reports follow SECURITY.md privately). Create a descriptive feature/fix/docs branch. Keep changes small; document the problem, alternatives, limitations and evidence. Use only original or appropriately licensed contributions and synthetic fixtures; never include client guidelines, personal data, private core material, secrets or content of uncertain provenance. By submitting, confirm you have the rights to contribute under the repository MIT license. Disclose material AI assistance and personally review/test the output. Do not misrepresent automated checks as proof of factual truth.

Run `python -m unittest discover -s tests -v` and add regression tests for behavior changes. Submit a PR, including test evidence, privacy/licensing checklist and documentation updates in both languages when relevant. Require all three Python matrix jobs to pass, resolve comments and obtain maintainer authorization before merge. An independent reviewer is recommended when available. No automatic merge or direct main pushes after bootstrap. The maintainer can decline changes outside project scope.

## Português brasileiro
Discuta primeiro o problema (falhas de segurança seguem SECURITY.md em privado). Crie branch descritiva feature/fix/docs. Faça alterações pequenas; documente problema, alternativas, limites e evidências. Utilize apenas contribuições originais ou devidamente licenciadas e exemplos sintéticos; nunca inclua diretrizes de clientes, dados pessoais, materiais do núcleo privado, segredos ou conteúdo de procedência incerta. Ao contribuir, confirme possuir direitos para contribuir sob a licença MIT do repositório. Informe assistência material de IA e revise/teste pessoalmente a saída. Não apresente verificações automáticas como prova de verdade factual.

Execute `python -m unittest discover -s tests -v` e adicione regressões quando alterar comportamentos. Abra PR com evidências de testes, checklist de privacidade/licença e documentação nos dois idiomas quando pertinente. Exija os três jobs da matriz Python aprovados, resolva comentários e obtenha autorização do mantenedor antes do merge. Recomenda-se revisor independente quando disponível. Sem merge automático ou push direto na main após a implantação inicial. O mantenedor pode recusar mudanças fora do escopo.
