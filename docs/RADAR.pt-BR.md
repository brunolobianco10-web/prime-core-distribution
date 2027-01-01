# Radar Fiscal · Do primeiro aviso à homologação

[English](RADAR.md) · [Exemplos](../examples/radar) · [Arquitetura](ARCHITECTURE.md)

Use Python 3.11 ou superior com SQLite, a partir da raiz do projeto. O exemplo é fictício e funciona sem rede. Escolha uma pasta confiável e comece com um nome de banco ainda não usado. Os comandos de importação criam e atualizam esse arquivo local. Se repetir o exercício inteiro, escolha outro nome para ver os estados intermediários desde o início.

## Acompanhe a inscrição

```bash
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/board.xml
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/extension.xml
python -m prime_core radar ingest --db radar.sqlite --source BOLETIM examples/radar/mirror.xml
python -m prime_core radar ingest --db radar.sqlite --source DIARIO examples/radar/dispute.xml
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/exam.xml
python -m prime_core radar list --db radar.sqlite --review-only
```

1. A banca informa 10/03/2027. Depois, altera a descrição para 17/03 sem mudar o título ou o link. Veja o alerta `changed` em `registration`.
2. Um boletim repete 17/03 com outro link. O Radar conserva a segunda evidência. O lote não gera outro alerta.
3. O diário indica 16/03 para a mesma revisão. A data de inscrição fica nula e a etapa entra em `review`. Duas cópias de uma data não eliminam a divergência.
4. A prova muda de 20/04 para 25/04. A consulta `list --review-only` ainda mostra a inscrição em aberto. Remova a opção para listar todos os concursos.

## Reconstrua a sequência

```bash
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/followup.xml
python -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --current
python -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --as-of 4
python -X utf8 -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --html > radar.html
```

A revisão 5 esclarece a inscrição em 17/03. A 6 informa resultado e recursos. A 7 registra a homologação. Abra `radar.html` no navegador e expanda cada linha para conferir a fonte, a posição do item e o SHA-256 dos bytes do arquivo. O redirecionamento `>` substitui o relatório anterior. Use um nome livre e um terminal com saída UTF-8.

`--current` omite o histórico. `--as-of 4` considera apenas as revisões até 4, incluindo as que chegaram atrasadas. O corte é pelo número da revisão. A ordem de chegada e a data da consulta não participam do cálculo.

## Formato aceito

Em cada `item` RSS 2.0 ou `entry` Atom, use título, link HTTPS e um campo de texto simples. No Atom, use `summary` no lugar de `description` e o atributo `href` no link. Mantenha o identificador desde a autorização, inclusive depois que sair o edital.

```xml
<pc:notice xmlns:pc="urn:prime:radar:1" contest="SERRA-2027-04" revision="2"/>
<description>Inscrições até 10/03/2027; Prova em 20/04/2027</description>
```

Para arquivos sem marcador que tratam inteiramente de uma única revisão de um concurso, acrescente `--contest SERRA-2027-04 --revision 2` ao comando `ingest`. Os dois parâmetros se aplicam ao lote inteiro. Se houver marcadores, todos devem coincidir com os parâmetros.

- A chave do concurso tem um código de até 32 caracteres começando com uma letra maiúscula ASCII e aceita também dígitos e sublinhado. Acrescente hífen, quatro dígitos para o ano, hífen e um identificador de um a oito dígitos. `04` e `4` são chaves distintas. Evite reutilizar uma chave para órgãos diferentes.
- Use revisões inteiras de 1 a 1.000.000 sem zeros iniciais, com a mesma numeração em todas as fontes. A versão maior de cada etapa prevalece. Um mesmo número pode incluir várias etapas. Uma etapa omitida permanece como estava.
- A fonte é um rótulo neutro com até 32 caracteres ASCII. Começa com letra e aceita letras, dígitos, hífen e sublinhado. Maiúsculas e minúsculas importam. O sistema confia nas identificações fornecidas.
- Use uma data válida `DD/MM/AAAA` após cada expressão abaixo. Separe as etapas por ponto e vírgula. Uma etapa só pode aparecer uma vez por registro. Não use texto livre, HTML, intervalos ou datas aproximadas.

| Expressão exata | Etapa na saída |
| --- | --- |
| Autorização em | `authorization` |
| Edital em | `notice` |
| Inscrições até | `registration` |
| Pagamento até | `payment` |
| Prova em | `exam` |
| Recursos até | `appeal` |
| Resultado em | `result` |
| Homologação em | `homologation` |

## Como interpretar os alertas

O Radar compara as datas candidatas antes e depois de cada lote. Informa `first_seen` na primeira observação sem conflito, `changed` quando uma data muda, `conflict` quando há alternativas na última revisão da etapa e `resolved` quando outra revisão da mesma etapa traz uma só data. Consulte `show` para ver todas as etapas intermediárias, inclusive repetições em revisões posteriores. Um arquivo vazio não cancela um concurso.

Uma cópia idêntica da mesma fonte é ignorada. A tentativa de vincular os mesmos bytes da mesma fonte a outra identidade é rejeitada. Para documentar uma nova revisão que repete exatamente o texto, use o marcador dentro do arquivo. Mantenha os originais para conferir as evidências. Os alertas refletem a ordem dos lotes. O histórico reconstruído com o mesmo conjunto de observações é independente da ordem.

## Falhas e verificação

Importe de 1 a 20 arquivos locais por lote de uma fonte. Cada arquivo aceita até 100 registros e 1.000.000 de bytes. O Radar valida o lote inteiro e grava em uma transação. Se algo falhar, nenhuma observação do lote é adicionada. Os códigos de saída são 0 para sucesso, inclusive com divergências, 2 para erro de entrada ou de consulta e 3 para falha de acesso ao banco. `file_index` indica a posição do arquivo a partir de 1 quando disponível.

```bash
python -m unittest discover -s tests -v
python -B tools/check_radar.py --smoke
python -B tools/check_radar.py
```

A verificação rápida usa 4.000 avisos. A completa usa 100.000 avisos em 1.000 arquivos e confere datas e evidências em duas bases temporárias, com ordem direta e inversa e repetição da primeira carga. A carga de escala usa uma etapa, inscrições. Os testes unitários e de integração cobrem os conflitos e as demais etapas.

O Radar não baixa editais, não interpreta PDFs e não decide qual fonte tem autoridade jurídica. A autenticidade dos avisos e a numeração das revisões ficam a cargo de quem prepara os dados. Use apenas exemplos sintéticos. [Cuidados com dados locais](../SECURITY.md).
