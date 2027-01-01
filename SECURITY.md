# Security / Segurança

These offline development tools require trusted local paths. Use synthetic data only. Do not supply credentials, CVs, confidential instructions, customer records or real private sources. The CLI reads user-selected local paths and bounded UTF-8 feed XML. The application makes no network requests.

As ferramentas de desenvolvimento exigem caminhos locais confiáveis. Use apenas dados sintéticos. Não forneça credenciais, currículos, instruções confidenciais, registros de clientes ou fontes privadas reais. A CLI lê caminhos locais escolhidos pelo usuário e arquivos XML de tamanho limitado em UTF-8. A aplicação funciona sem requisições de rede.

CI uses read-only repository permissions and pinned action commits. No automatic writes to main or scheduled data collection are configured. Before any public release, review pinned action provenance, license, history, secret scanning, and the actual repository rules; CI configuration is not a substitute for branch protection. External PR workflows must be reviewed before approval, use GitHub-hosted runners, and must not receive production credentials or access to private repositories.

CI usa permissões de leitura e commits fixados de Actions. Não há escrita automática na main ou coleta agendada. Antes de lançar, revise procedência de Actions, licença, histórico, busca de segredos e regras do repositório; CI não substitui proteção de branch. Workflows de PRs externos devem ser revisados antes da aprovação, usar runners hospedados pelo GitHub e não receber credenciais de produção nem acesso a repositórios privados.

Report suspected vulnerabilities privately to the maintainer through an approved contact channel. Do not post credentials or private samples in public issues. A reporting contact must be confirmed before release.

Reporte vulnerabilidades em canal privado aprovado pelo mantenedor. Não poste credenciais ou amostras privadas em issues públicas. Confirmar canal de contato antes do lançamento.

## Radar Fiscal

Use a dedicated, trusted local directory and an empty, new `.sqlite` file. The optional Radar commands store contest IDs, source labels, revisions, dates, positions and SHA-256 file digests without encryption. The same metadata can appear in reports. Use invented labels and synthetic feeds only. Keep the database, journals, local inputs and generated reports out of version control. Keep the original files locally to verify reported digests. Source labels and revision numbers are supplied by the operator. No source is authenticated.

Use uma pasta local confiável e exclusiva e um novo arquivo `.sqlite`. Os comandos opcionais do Radar gravam identificadores de concursos, fontes, revisões, datas, posições e resumos SHA-256 dos arquivos sem criptografia. Esses metadados podem aparecer nos relatórios. Use apenas rótulos inventados e arquivos fictícios. Mantenha o banco, os arquivos auxiliares do SQLite, as entradas locais e os relatórios gerados fora do controle de versão. Guarde os originais localmente para conferir os resumos. A pessoa que importa os dados informa as fontes e as revisões. O Radar não autentica fontes.

## Feed input limits / Limites de entrada

UTF-8 declarations, RSS structure and reference syntax are checked more strictly. The scanner rejects DTD/entity declarations, oversized inputs, unexpected RSS versions/channel counts and explicit URL credentials, backslashes and control characters. URL checks remain syntactic: no network, DNS or ownership verification. The application still requires trusted local paths; it is not a sandbox or a full XML schema validator. Do not expose it as an untrusted multi-user service without a separate security review.

Declarações UTF-8, estrutura RSS e sintaxe de referências são verificadas com maior rigor. O coletor rejeita DTD/entidades, entradas excessivas, versões/quantidades de canais RSS inesperadas e credenciais explícitas, barras invertidas e caracteres de controle em URLs. A validação de URL continua sintática, sem rede, DNS ou verificação de titularidade. A aplicação exige caminhos locais confiáveis; não é sandbox nem validador completo de esquema XML. Não expor como serviço multiusuário sem auditoria específica.

Keep personal, regulated, third-party and confidential records out of test inputs and reports. The file checks do not detect sensitive content. Use neutral source labels in the Python API. See [architecture](docs/ARCHITECTURE.md) for file restrictions and in-memory data handling.

Mantenha dados pessoais, regulados, de terceiros e confidenciais fora das entradas e dos relatórios. As verificações de arquivos não detectam conteúdo sensível. Use identificadores neutros na API Python. Consulte a [arquitetura](docs/ARCHITECTURE.md) para conferir as restrições de arquivos e o uso de dados em memória.

## Responsible disclosure / Divulgação responsável

**Responsible disclosure policy for the feed tools. Reporting channels depend on repository settings. / Política de divulgação responsável para as ferramentas de feeds. Os canais dependem das configurações do repositório.**

## English
Supported scope: the current PRIME CORE Open feed tools and their synthetic fixtures. The separate private core, third-party infrastructure and real user data are out of scope. Do not access third-party systems or submit confidential data. This project is not a production sandbox or a comprehensive XML validator.

Report privately through GitHub's Report a vulnerability form in the Security tab once it is enabled. If that form is unavailable, use a private channel explicitly approved by the maintainer. If neither is available, request a private contact route without disclosing the vulnerability. Do not assume private reporting is enabled until the form is visible. Do not open a public issue containing exploit details, credentials or private data. Provide version, affected component, minimal synthetic reproduction, observed/expected result and impact; redact secrets and identities. No bounty is promised.

Proposed service targets, subject to maintainer availability: acknowledgement within 7 calendar days, initial triage within 14, progress updates as appropriate. Triage severity and scope, reproduce privately, prepare regression tests and fixes, run CI and coordinate disclosure with the reporter. Agree a reasonable disclosure date based on impact and remediation; no automatic publication. Credit only with consent. No promise of a fixed resolution date or blanket legal safe harbor.

## Português brasileiro
Escopo: ferramentas de feeds do PRIME CORE Open e seus exemplos sintéticos. Núcleo privado separado, infraestrutura de terceiros e dados reais estão fora do escopo. Não acessar sistemas de terceiros nem enviar dados confidenciais. O projeto não é sandbox de produção nem validador XML integral.

Reporte de forma privada pelo formulário Report a vulnerability na aba Security quando habilitado. Se o formulário estiver indisponível, utilize canal privado expressamente aprovado pelo mantenedor. Sem ambos os canais, solicite contato privado sem revelar a falha. Não presuma que o recurso está habilitado até visualizar o formulário. Não abra issue pública contendo detalhes de exploração, credenciais ou dados privados. Informe versão, componente, reprodução sintética mínima, resultado observado/esperado e impacto; oculte segredos e identidades. Não há recompensa prometida.

Metas propostas, sujeitas à disponibilidade: confirmação em até 7 dias corridos, triagem inicial em até 14 dias e atualizações conforme o caso. Classificar gravidade e escopo, reproduzir em privado, preparar testes de regressão e correção, executar CI e coordenar divulgação com o relator. Acordar data razoável de divulgação conforme impacto e remediação, sem publicação automática. Crédito somente mediante consentimento. Sem promessa de prazo fixo de solução ou imunidade jurídica ampla.
