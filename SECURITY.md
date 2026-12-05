# Security / Segurança

This review candidate is not a production service. Use synthetic data only. Do not supply credentials, CVs, confidential instructions, customer records or real private sources. The CLI reads user-selected local paths and bounded UTF-8 XML/JSON; do not give it untrusted filesystem paths. No network requests or model calls are made by the application. No arbitrary external actions are implemented.

Este candidato não é serviço de produção. Use apenas dados sintéticos. Não forneça credenciais, currículos, instruções confidenciais, registros de clientes ou fontes privadas reais. A CLI lê caminhos locais escolhidos pelo usuário e XML/JSON limitados; não forneça caminhos de arquivo não confiáveis. A aplicação não faz chamadas de rede ou modelos nem ações externas arbitrárias.

CI uses read-only repository permissions and pinned action commits. No automatic writes to main or scheduled data collection are configured. Before any public release, review pinned action provenance, license, history, secret scanning, and the actual repository rules; CI configuration is not a substitute for branch protection.

CI usa permissões de leitura e commits fixados de Actions. Não há escrita automática na main ou coleta agendada. Antes de lançar, revise procedência de Actions, licença, histórico, busca de segredos e regras do repositório; CI não substitui proteção de branch.

Report suspected vulnerabilities privately to the maintainer through an approved contact channel. Do not post credentials or private samples in public issues. A reporting contact must be confirmed before release.

Reporte vulnerabilidades em canal privado aprovado pelo mantenedor. Não poste credenciais ou amostras privadas em issues públicas. Confirmar canal de contato antes do lançamento.

## RC2 input hardening / Validação reforçada RC2

UTF-8 declarations, RSS structure and reference syntax are checked more strictly. The scanner rejects DTD/entity declarations, oversized inputs, unexpected RSS versions/channel counts and explicit URL credentials, backslashes and control characters. URL checks remain syntactic: no network, DNS or ownership verification. The application still requires trusted local paths; it is not a sandbox or a full XML schema validator. Do not expose it as an untrusted multi-user service without a separate security review.

Declarações UTF-8, estrutura RSS e sintaxe de referências são verificadas com maior rigor. O coletor rejeita DTD/entidades, entradas excessivas, versões/quantidades de canais RSS inesperadas e credenciais explícitas, barras invertidas e caracteres de controle em URLs. A validação de URL continua sintática, sem rede, DNS ou verificação de titularidade. A aplicação exige caminhos locais confiáveis; não é sandbox nem validador completo de esquema XML. Não expor como serviço multiusuário sem auditoria específica.
