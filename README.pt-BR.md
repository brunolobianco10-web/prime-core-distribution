# PRIME CORE Open — 2.0.0rc2

**Versão candidata (RC2) — experimental, não indicada para produção.** [English](README.md)

PRIME CORE Open é um conjunto de ferramentas Python auditáveis para experimentar avaliação de IA com evidências e fluxos supervisionados de informação. A arquitetura separa verificações determinísticas de julgamento humano. A edição pública candidata utiliza exemplos sintéticos e não contém configuração privada, histórico Git ou dados operacionais do projeto original.

## Compare publicações com o [PRIME Feed](prime_feed/README.pt-BR.md)

Execute `python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml` para localizar entradas novas, ausentes ou com título alterado. O PRIME Feed funciona apenas com a própria pasta e a biblioteca padrão do Python. O comando original `prime_core scan` continua verificando a cobertura das fontes, e `prime_core evaluate` continua conferindo citações.

## O que funciona nesta versão

- Verifica se trechos citados existem literalmente nas fontes fornecidas e identifica referências ausentes ou divergentes.
- Lê snapshots locais RSS 2.0/Atom, conta duplicatas e registros inválidos, e diferencia cobertura saudável, degradada e indisponível. A RC2 rejeita declarações XML de codificação incompatível, versões RSS diferentes de 2.0, canais diretos ausentes ou múltiplos e itens diretamente na raiz. Snapshots vazios com estrutura suportada continuam válidos; o parser não certifica todo o esquema RSS/Atom.
- Oferece uma rubrica bilíngue e exige revisão humana.
- A aplicação funciona offline, sem credenciais, APIs de modelos ou dependências externas.

Correspondência literal não comprova inferência, verdade factual ou qualidade geral da resposta. O revisor fornece as alegações e fontes. Não há extração automática de todas as alegações, validação externa de URLs, navegação, contato com terceiros nem agentes LLM autônomos.

## Como executar

Na raiz, com Python 3.11 ou superior:

```bash
python -m unittest discover -s tests -v
python -m prime_core evaluate examples/case_ptbr.json
python -m prime_core scan examples/feed_ok.xml
python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml
```

O último exemplo termina intencionalmente com código 2 e informa cobertura degradada. Executar a avaliação com sucesso não significa aprovar a resposta. Consulte [arquitetura](docs/ARCHITECTURE.md), [rubrica](docs/RUBRIC.md), [segurança](SECURITY.md) e [contribuição](CONTRIBUTING.md).

## Roadmap (não implementado)

Adaptadores opcionais de modelos, verificação independente de fontes, ampliação de conjuntos PT-BR com consentimento e licenças, calibração e métricas de concordância humana. Integrações futuras com rede ou modelos exigem aprovação, privacidade e limites de custo.

## Licenciamento

O software e a documentação que o acompanha neste repositório sanitizado são licenciados sob a [licença MIT](LICENSE).

Copyright (c) 2026 Bruno da Silva Lo Bianco.

Desenvolvido como projeto independente sob a direção do mantenedor, com assistência de IA. O mantenedor confirmou possuir os direitos ou autorizações necessários para licenciar os componentes selecionados. A licença não abrange o núcleo privado separado, seus dados operacionais, materiais confidenciais ou outros componentes excluídos.

Os termos da licença MIT regem as cópias do software abrangido. A visibilidade do repositório, o status de lançamento e a aceitação de contribuições são decisões distintas. As contribuições estão sujeitas à [revisão do mantenedor e aos controles do repositório](CONTRIBUTING.md).
