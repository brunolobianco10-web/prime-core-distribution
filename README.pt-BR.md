# PRIME CORE Open · Ferramentas offline para feeds

[English](README.md) · [MIT](LICENSE) · [Histórico](CHANGELOG.md)

Uma biblioteca anunciou três eventos na segunda e três na terça. O que mudou na programação? Estas ferramentas em Python verificam quais arquivos RSS 2.0 e Atom locais podem ser lidos e comparam as publicações pelo endereço de cada item. Os exemplos são fictícios. A aplicação usa a biblioteca padrão e funciona sem conexão.

## Radar Fiscal · Acompanhe as retificações

O prazo de inscrição passou de 10 para **17 de março** na descrição de um aviso. O título e o link continuaram iguais. Uma segunda fonte repetiu a nova data e uma terceira indicou **16 de março**. Qual data o calendário deve mostrar?

[Execute o exemplo com seis arquivos fictícios](docs/RADAR.pt-BR.md). O novo comando `radar` agrupa as informações por identificador do concurso, revisão e etapa. Uma data em disputa fica em aberto até o esclarecimento. Consulte as evidências e revisões anteriores em JSON ou em um relatório HTML local. O Radar usa um arquivo SQLite escolhido por você. Os comandos `scan`, `inspect` e `diff` abaixo continuam aceitando feeds comuns.

## Experimente

Use Python 3.11 ou superior na raiz do repositório. A execução dispensa pacotes adicionais, contas e credenciais.

```bash
python -m prime_core scan examples/feed_ok.xml
python -m prime_feed inspect prime_feed/examples/before.xml
python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml
python -m unittest discover -s tests -v
```

| Comando | Pergunta | Resultado do exemplo |
| --- | --- | --- |
| `scan` | Quais arquivos puderam ser lidos? | Três itens, dois links válidos distintos e um repetido. |
| `inspect` | O arquivo permite uma comparação? | Três links distintos, sem itens inválidos ou títulos conflitantes. |
| `diff` | Quais itens mudaram entre as duas cópias do mesmo feed? | Um entrou, um saiu da lista, um mudou de título e um ficou igual. |

Um evento pode deixar de aparecer porque o feed exibe um período mais curto. Confira a publicação original antes de concluir que houve cancelamento. Se a leitura de um dos arquivos falhar, o programa suspende a comparação.

## Como interpretar um link repetido

O campo `availability` do comando `scan` mostra a fração dos arquivos locais que o leitor conseguiu processar. Cada endereço válido conta uma vez no conjunto, independentemente do título. Para comparar o resultado com o de `diff`, use os mesmos arquivos do exemplo.

```bash
python -m prime_core scan prime_feed/examples/before.xml prime_feed/examples/after.xml
```

- **Entre arquivos**, as seis entradas contêm quatro endereços distintos e duas repetições. O relatório de `diff` conta um item inalterado e uma mudança de título. As posições indicam o item 1 do primeiro arquivo e a entrada 3 do segundo. Abra os dois arquivos XML para ver que a leitura passou de sábado para domingo.
- **No mesmo arquivo**, dois títulos diferentes para um único endereço ainda podem gerar um resultado `healthy` em `scan`, com zero entradas inválidas. Use `inspect` para localizar o conflito. Enquanto ele persistir, `diff` retorna `null` em `changes` e `positions`.

## Como testar o leitor sob carga

Uma falha de exportação pode parecer um calendário vazio. Agora o leitor suspende a comparação ao encontrar texto solto como `Export failed` diretamente no canal. Os [testes de comparação](prime_feed/tests/test_invariants.py) conferem 7.225 pares curtos de RSS e Atom com um cálculo independente baseado em conjuntos.

A varredura lê um arquivo por vez. Para medir o consumo de memória e o tempo de execução no seu computador, execute `python tools/measure_scan.py`. Veja o [método e os limites](docs/ARCHITECTURE.md#teste-em-lote).

## Entradas e resultados

- Use apenas arquivos locais confiáveis com dados fictícios e extensão `.xml`, `.rss` ou `.atom`. Cada arquivo deve estar em UTF-8, ter até 1.000.000 de bytes e conter no máximo 100 itens. Mantenha dados pessoais, regulados e confidenciais, credenciais e links privados fora dos arquivos.
- O comando `scan` aceita de 1 a 20 arquivos. Para simular falha parcial, execute `python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml` (código 2). Para falha total, execute `python -m prime_core scan examples/feed_bad.xml` (código 3). Um arquivo legível ainda pode conter itens inválidos. Confira `counts.invalid` mesmo se o código for 0.
- Os comandos imprimem JSON com contagens, posições ou códigos de diagnóstico. Omitem títulos, links e caminhos de arquivo. O leitor verifica parte das regras de RSS e Atom e não acessa os links.

Consulte o [guia de comparação](prime_feed/README.pt-BR.md), a [arquitetura e os limites](docs/ARCHITECTURE.md), a [política de segurança](SECURITY.md) e o [guia de contribuição](CONTRIBUTING.md).

## Versão em desenvolvimento

A mudança quebra a compatibilidade com a versão 2.0.0rc2. O desenvolvimento ativo se concentra exclusivamente em feeds. Consulte as [notas de migração e o histórico](CHANGELOG.md) antes de atualizar uma instalação anterior. O desenvolvimento teve assistência de IA. A [licença MIT](LICENSE) abrange o software e a documentação publicados.
