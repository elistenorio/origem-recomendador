# origem-recomendador

Mockup do **Módulo de Recomendação de Produtos** do **Origem**, implementado em [BentoML](https://www.bentoml.com/) (AV1 e AV2, Inteligência Artificial Aplicada).

O Origem é uma plataforma que conecta artesãos e produtores criativos a compradores. O módulo de recomendação sugere peças artesanais nas páginas inicial e de produto, combinando **similaridade** (mesma técnica e mesmo polo de origem), **popularidade** (vendas e visualizações) e **disponibilidade** (estoque e publicação).

Na AV2, o módulo passou a chegar aos dados só por **funções de acesso** e a registrar em **log** cada vez que usa os dados.

A especificação da AV1 está em [`docs/`](docs/):

- [`product.md`](docs/product.md): problema, público e objetivo do módulo
- [`requirements.md`](docs/requirements.md): requisitos funcionais (RF) e não funcionais (RNF)
- [`design.md`](docs/design.md): arquitetura, regra de recomendação e contrato da API

## Equipe

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/elistenorio">
        <img src="https://github.com/elistenorio.png" width="100px;" alt="Foto de elistenorio"/><br/>
        <sub><b>Elis Tenório</b></sub><br/>
        <sub>@elistenorio</sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/netokemon">
        <img src="https://github.com/netokemon.png" width="100px;" alt="Foto de netokemon"/><br/>
        <sub><b>Aguinaldo Neto</b></sub><br/>
        <sub>@netokemon</sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/eulalialbuquerque">
        <img src="https://github.com/eulalialbuquerque.png" width="100px;" alt="Foto de eulalialbuquerque"/><br/>
        <sub><b>Eulália Albuquerque</b></sub><br/>
        <sub>@eulalialbuquerque</sub>
      </a>
    </td>
  </tr>
</table>

## Estrutura do repositório

```
├── dados/
│   └── catalogo.json    # catálogo de peças (os dados do módulo)
├── logs/
│   └── uso_dados.jsonl  # log de uso dos dados (uma linha por chamada)
├── docs/                # especificação da AV1
├── acesso_dados.py      # funções de acesso aos dados
├── service.py           # serviço BentoML (regra de recomendação)
├── resumo_log.py        # resumo do log
├── pyproject.toml       # dependências
├── uv.lock              # versões travadas
├── .python-version      # versão do Python (3.13)
├── README.md
└── LICENSE
```

## 1. Como instalar e rodar

### Pré-requisitos

- [Git](https://git-scm.com/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/), gerenciador de projetos Python. Ele baixa sozinho o Python 3.13 usado no projeto.

Para instalar o uv:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Depois de instalar, abra um terminal novo para o comando `uv` ser reconhecido.

### Instalação

```bash
git clone https://github.com/elistenorio/origem-recomendador.git
cd origem-recomendador
uv sync
```

O `uv sync` cria o ambiente virtual e instala exatamente as versões travadas no `uv.lock`.

Não há etapa de carga dos dados: o catálogo já vem no repositório, em [`dados/catalogo.json`](dados/catalogo.json), e o serviço lê o arquivo a cada chamada.

### Como subir o serviço

```bash
uv run bentoml serve service:RecomendadorOrigem
```

Espere a mensagem `Service RecomendadorOrigem initialized`. O serviço fica disponível em `http://localhost:3000` enquanto o terminal estiver aberto (para parar: `Ctrl + C`).

Se aparecer o erro `uv trampoline failed to canonicalize script path`, use `uv run python -m bentoml serve service:RecomendadorOrigem`, que faz a mesma coisa.

Abrindo `http://localhost:3000` no navegador, aparece a documentação interativa (Swagger), onde também dá para testar o endpoint pelo botão **Try it out**.

## 2. Dicionário de dados

O módulo usa um único conjunto de dados: o catálogo de peças, em [`dados/catalogo.json`](dados/catalogo.json). Os nomes e números são fictícios, sem dados pessoais; as técnicas e os polos são tradições reais do artesanato pernambucano.

| Campo | O que significa no negócio |
|---|---|
| `peca_id` | Identificador único da peça no catálogo do Origem. É por ele que o site informa qual peça o comprador está vendo. |
| `tecnica_artesanal` | Técnica com que a peça foi feita, como cerâmica, renda renascença ou xilogravura. Peças da mesma técnica são consideradas parecidas. |
| `polo_origem` | Cidade ou polo artesanal de onde a peça vem, como Caruaru ou Poção. Mesma técnica e mesmo polo indicam as peças mais parecidas. |
| `estoque` | Quantas unidades estão à venda. Peça com estoque 0 não é recomendada. |
| `publicada` | Se a peça está visível na loja. Peça despublicada não é recomendada. |
| `vendas_janela` | Vendas da peça nos últimos 30 dias. Na popularidade, cada venda vale por 5 visualizações. |
| `visualizacoes_janela` | Quantas vezes a página da peça foi vista nos últimos 30 dias. Também entra na popularidade. |
| `nome` | Nome exibido ao comprador. O módulo não usa esse campo; ele serve só para leitura. |

**Campo calculado:** a `popularidade` (de 0 a 1) não fica no arquivo. O `service.py` calcula a partir de `vendas_janela` e `visualizacoes_janela`, comparando cada peça com a mais procurada entre as que estão à venda.

### Casos difíceis incluídos de propósito

- **Peças sem semelhantes:** p-12, p-13 e p-14 são as únicas da sua técnica. Se o comprador estiver vendo uma delas, a recomendação sai só por popularidade.
- **Peça sem procura:** a p-03 nunca vendeu nem foi vista, então sua popularidade é 0.
- **Peças indisponíveis:** a p-07 está esgotada e a p-08 está despublicada. Nenhuma das duas pode ser recomendada.
- **Identificador inexistente:** a p-99 não está no catálogo e é testada na chamada 3 (seção 4).
- **Comprador sem histórico:** o mockup não guarda histórico, então toda chamada usa a estratégia `cold_start`.

### Catálogo

| `peca_id` | Nome | Técnica | Polo | Estoque | Publicada | Vendas | Visualizações | Popularidade |
|---|---|---|---|---|---|---|---|---|
| p-01 | Lampião e Maria Bonita | Cerâmica | Caruaru | 5 | sim | 40 | 350 | 0,97 |
| p-02 | Trio de forró | Cerâmica | Caruaru | 3 | sim | 12 | 150 | 0,82 |
| p-03 | Bumba meu boi | Cerâmica | Caruaru | 2 | sim | 0 | 0 | 0,00 |
| p-04 | Conjunto Maracatu | Cerâmica | Caruaru | 4 | sim | 20 | 210 | 0,88 |
| p-05 | São Francisco de Assis | Cerâmica | Tracunhaém | 6 | sim | 26 | 250 | 0,92 |
| p-06 | Santo Antônio | Cerâmica | Tracunhaém | 2 | sim | 5 | 90 | 0,73 |
| p-07 | Toalha de mesa redonda | Renda renascença | Poção | **0** | sim | 60 | 500 | — |
| p-08 | Caminho de mesa | Renda renascença | Poção | 3 | **não** | 32 | 300 | — |
| p-09 | Centro de mesa | Renda renascença | Poção | 4 | sim | 15 | 180 | 0,85 |
| p-10 | Jogo americano | Renda renascença | Poção | 5 | sim | 7 | 105 | 0,76 |
| p-11 | Toalha de bandeja | Renda renascença | Pesqueira | 3 | sim | 9 | 125 | 0,79 |
| p-12 | Gravura Festa de São João | Xilogravura | Bezerros | 10 | sim | 52 | 400 | 1,00 |
| p-13 | Boneco de mamulengo | Entalhe em madeira | Glória do Goitá | 8 | sim | 3 | 80 | 0,70 |
| p-14 | Bata bordada | Bordado manual | Passira | 7 | sim | 2 | 65 | 0,67 |

São 12 peças disponíveis. A p-07 e a p-08 não têm popularidade porque não estão à venda e não entram no cálculo.

## 3. Funções de acesso

O módulo (`service.py`) chega aos dados só por estas duas funções, em [`acesso_dados.py`](acesso_dados.py). A rota não abre o arquivo do catálogo. As contas da recomendação (popularidade, similaridade e pontuação) ficam no `service.py`.

| Função | O que devolve | Quando não encontra nada | Quando é chamada |
|---|---|---|---|
| `listar_pecas_disponiveis(chamador)` | As peças com estoque e publicadas | Lista vazia | Em toda chamada à API |
| `buscar_peca(peca_id, chamador)` | A peça com esse `peca_id`, disponível ou não | `None`; o log registra `erro` com `peca_nao_encontrada`, e a recomendação segue sem similaridade | Quando a chamada informa `peca_referencia_id` |

Cada chamada a uma dessas funções acrescenta uma linha em `logs/uso_dados.jsonl` (seção 4).

Para ver a resposta do módulo mudar quando um dado muda, veja o [Apêndice A](#apêndice-a-experiência-de-alterar-um-dado).

## 4. Como gerar o log

Gerar o log é usar o módulo. Você chama a API, a API chama as funções de acesso, e cada função grava uma linha no log. Não é preciso chamar as funções diretamente.

1. No terminal 1, suba o serviço ([seção 1](#1-como-instalar-e-rodar)) e deixe-o rodando.
2. No terminal 2, na pasta do projeto, faça as três chamadas abaixo, com `curl` ou PowerShell. Cada uma simula o site do Origem pedindo recomendações.
3. Abra [`logs/uso_dados.jsonl`](logs/uso_dados.jsonl): as três chamadas acrescentam 5 linhas no fim do arquivo.

O repositório já vem com as 5 linhas geradas por estas três chamadas, que são a base das respostas da seção 6. As suas linhas aparecem no fim do arquivo, depois delas.

Os comandos usam `curl` (Linux, macOS ou Git Bash). Para o PowerShell, veja os [comandos equivalentes](#no-powershell) logo depois. Os campos `recomendacao_id` e `gerado_em` da resposta mudam a cada chamada.

### Chamada 1: página inicial, visitante sem histórico

```bash
curl -s -X POST http://localhost:3000/v1/recomendacoes \
  -H "Content-Type: application/json" \
  -d '{"sessao_id": "s-001", "contexto": "pagina_inicial"}' \
  | uv run python -m json.tool
```

Resposta esperada (`estrategia: "cold_start"`), em ordem de popularidade. A p-07 e a p-08 não aparecem:

| Posição | Peça | Pontuação | Critérios |
|---|---|---|---|
| 1 | p-12 | 1.0 | popularidade |
| 2 | p-01 | 0.97 | popularidade |
| 3 | p-05 | 0.92 | popularidade |
| 4 | p-04 | 0.88 | popularidade |
| 5 | p-09 | 0.85 | popularidade |
| 6 | p-02 | 0.82 | popularidade |
| 7 | p-11 | 0.79 | popularidade |
| 8 | p-10 | 0.76 | popularidade |
| 9 | p-06 | 0.73 | popularidade |
| 10 | p-13 | 0.7 | popularidade |

Grava **1 linha** no log: `listar_pecas_disponiveis`.

### Chamada 2: página de produto, comprador vendo a p-04

```bash
curl -s -X POST http://localhost:3000/v1/recomendacoes \
  -H "Content-Type: application/json" \
  -d '{"sessao_id": "s-002", "contexto": "pagina_produto", "peca_referencia_id": "p-04"}' \
  | uv run python -m json.tool
```

Resposta esperada. A p-04 é Cerâmica de Caruaru, então as peças vêm em três grupos: mesma técnica e mesmo polo (p-01, p-02, p-03), mesma técnica e outro polo (p-05, p-06) e depois as demais. A p-03 vem antes da p-05 mesmo com menos pontos, porque está num grupo mais parecido:

| Posição | Peça | Pontuação | Critérios |
|---|---|---|---|
| 1 | p-01 | 0.99 | similaridade, popularidade |
| 2 | p-02 | 0.95 | similaridade, popularidade |
| 3 | p-03 | 0.7 | similaridade |
| 4 | p-05 | 0.76 | similaridade, popularidade |
| 5 | p-06 | 0.71 | similaridade, popularidade |
| 6 | p-12 | 0.3 | popularidade |
| 7 | p-09 | 0.26 | popularidade |
| 8 | p-11 | 0.24 | popularidade |
| 9 | p-10 | 0.23 | popularidade |
| 10 | p-13 | 0.21 | popularidade |

Grava **2 linhas** no log: `buscar_peca` com `p-04` e `listar_pecas_disponiveis`.

### Chamada 3: peça inexistente (caso difícil)

```bash
curl -s -X POST http://localhost:3000/v1/recomendacoes \
  -H "Content-Type: application/json" \
  -d '{"sessao_id": "s-003", "contexto": "pagina_produto", "peca_referencia_id": "p-99"}' \
  | uv run python -m json.tool
```

Resposta esperada: as mesmas peças e pontuações da chamada 1. A p-99 não existe, então a recomendação segue sem similaridade (RF-01), e a API responde normalmente.

Grava **2 linhas** no log: `buscar_peca` com `p-99`, com status `erro`, e `listar_pecas_disponiveis`.

### No PowerShell

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:3000/v1/recomendacoes -ContentType "application/json" -Body '{"sessao_id": "s-001", "contexto": "pagina_inicial"}' | ConvertTo-Json -Depth 5
```

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:3000/v1/recomendacoes -ContentType "application/json" -Body '{"sessao_id": "s-002", "contexto": "pagina_produto", "peca_referencia_id": "p-04"}' | ConvertTo-Json -Depth 5
```

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:3000/v1/recomendacoes -ContentType "application/json" -Body '{"sessao_id": "s-003", "contexto": "pagina_produto", "peca_referencia_id": "p-99"}' | ConvertTo-Json -Depth 5
```

### Linhas no log

As três chamadas geram estas 5 linhas em `logs/uso_dados.jsonl` (a `data_hora` muda):

```json
{"data_hora": "2026-11-27T13:49:36-03:00", "funcao": "listar_pecas_disponiveis", "chamador": "POST /v1/recomendacoes", "parametros": {}, "registros": 12, "ids": ["p-01", "p-02", "p-03", "p-04", "p-05", "p-06", "p-09", "p-10", "p-11", "p-12", "p-13", "p-14"], "status": "sucesso"}
{"data_hora": "2026-11-27T13:49:38-03:00", "funcao": "buscar_peca", "chamador": "POST /v1/recomendacoes", "parametros": {"peca_id": "p-04"}, "registros": 1, "ids": ["p-04"], "status": "sucesso"}
{"data_hora": "2026-11-27T13:49:38-03:00", "funcao": "listar_pecas_disponiveis", "chamador": "POST /v1/recomendacoes", "parametros": {}, "registros": 12, "ids": ["p-01", "p-02", "p-03", "p-04", "p-05", "p-06", "p-09", "p-10", "p-11", "p-12", "p-13", "p-14"], "status": "sucesso"}
{"data_hora": "2026-11-27T13:49:40-03:00", "funcao": "buscar_peca", "chamador": "POST /v1/recomendacoes", "parametros": {"peca_id": "p-99"}, "registros": 0, "ids": [], "status": "erro", "detalhe": "peca_nao_encontrada"}
{"data_hora": "2026-11-27T13:49:40-03:00", "funcao": "listar_pecas_disponiveis", "chamador": "POST /v1/recomendacoes", "parametros": {}, "registros": 12, "ids": ["p-01", "p-02", "p-03", "p-04", "p-05", "p-06", "p-09", "p-10", "p-11", "p-12", "p-13", "p-14"], "status": "sucesso"}
```

Três linhas que mostram o módulo usando os dados:

- **Linha 1:** `listar_pecas_disponiveis` devolveu 12 peças. A p-07 e a p-08 não estão em `ids`, porque não estão à venda.
- **Linha 2:** `buscar_peca` buscou a p-04, a peça que o comprador está vendo, e achou 1 registro.
- **Linha 4:** `buscar_peca` buscou a p-99 e não achou nada: `status: "erro"`, `detalhe: "peca_nao_encontrada"`.

| Campo | O que é |
|---|---|
| `data_hora` | Data e hora da chamada, com fuso |
| `funcao` | Função de acesso chamada |
| `chamador` | Rota que chamou a função |
| `parametros` | Parâmetros da função, só identificadores |
| `registros` | Quantos registros a função devolveu |
| `ids` | Quais `peca_id` a função devolveu |
| `status` | `sucesso` ou `erro` |
| `detalhe` | Motivo do erro (só quando `status` é `erro`) |

## 5. Como ver o resumo

```bash
uv run python resumo_log.py
```

Saída para o log que vem no repositório (as 5 linhas acima):

```
Chamadas por função
  listar_pecas_disponiveis   3
  buscar_peca                2

Erros: 1
  buscar_peca {"peca_id": "p-99"} -> peca_nao_encontrada

Peças mais consultadas
  p-04  4
  p-01  3
  p-02  3
  p-03  3
  p-05  3
  p-06  3
  p-09  3
  p-10  3
  p-11  3
  p-12  3
  p-13  3
  p-14  3

Peças nunca consultadas
  p-07, p-08
```

Cada nova rodada das três chamadas aumenta as contagens (por exemplo, `listar_pecas_disponiveis` passa para 6), mas as conclusões não mudam.

O script lê o catálogo direto para saber quais peças existem. Ele não é o módulo de IA, e usar `listar_pecas_disponiveis` gravaria linhas novas no próprio log que ele está resumindo.

## 6. Respostas

**(a) Qual dado o módulo mais usa?** A lista de peças à venda: `listar_pecas_disponiveis` roda em toda chamada (3 das 5 linhas), e dela saem as vendas e visualizações que viram a popularidade. Entre as peças, a mais consultada é a p-04 (4 vezes), porque aparece em todas as listas e ainda foi buscada como referência.

**(b) Algum dado nunca foi usado? O que isso sugere?** Sim: a p-07 e a p-08 nunca chegaram ao módulo. A p-07 está esgotada e é a peça com mais vendas e visualizações do catálogo; a p-08 está despublicada e teve 32 vendas no período. Isso sugere demanda perdida: vale repor a p-07 e rever por que a p-08 saiu da loja.

**(c) Houve erro? Por quê?** Sim, um: `buscar_peca` com `p-99`, um identificador que não existe no catálogo. Na prática, seria um link quebrado ou uma peça removida. O módulo não falhou: seguiu sem similaridade (RF-01) e devolveu as peças mais populares, mas o erro ficou registrado para a equipe investigar.

## 7. Declaração de uso de IA generativa

Nesta entrega, usamos IA generativa (Claude Code, da Anthropic) como ferramenta de apoio no planejamento da implementação, na escrita do código e na reorganização deste README. As sugestões da IA foram avaliadas pela equipe, que tomou as decisões de projeto e fez a revisão do código e do texto.

## Apêndice A: experiência de alterar um dado

1. Com o serviço rodando, faça a chamada 1. A p-12 está em 1º lugar, com 1.0.
2. Em `dados/catalogo.json`, troque o `estoque` da p-12 de `10` para `0` e salve. Não precisa reiniciar o serviço.
3. Repita a chamada 1. A resposta muda:

| Posição | Peça | Pontuação |
|---|---|---|
| 1 | p-01 | 1.0 |
| 2 | p-05 | 0.94 |
| 3 | p-04 | 0.91 |
| 4 | p-09 | 0.88 |
| 5 | p-02 | 0.85 |
| 6 | p-11 | 0.81 |
| 7 | p-10 | 0.78 |
| 8 | p-06 | 0.75 |
| 9 | p-13 | 0.72 |
| 10 | p-14 | 0.69 |

A p-12 sumiu da lista e a p-14 entrou em 10º. A p-12 era a peça mais procurada entre as que estão à venda, então era a régua da popularidade. Sem ela, a régua passa a ser a p-01 e **todas as pontuações mudam**. No log, a nova linha de `listar_pecas_disponiveis` mostra `registros: 11`.

4. Desfaça a alteração com `git restore dados/catalogo.json`. As linhas geradas pela experiência ficam no log, como as de qualquer outra chamada.

<details>
<summary><b>Apêndice B: contrato da API</b></summary>

### `POST /v1/recomendacoes`

**Entrada** (corpo JSON):

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `sessao_id` | texto | Sim | Identificador da sessão do comprador |
| `contexto` | texto | Sim | `"pagina_inicial"` ou `"pagina_produto"` |
| `peca_referencia_id` | texto | Não | Peça que o comprador está vendo. Se não existir no catálogo, a similaridade é ignorada: a API responde normalmente e o log registra o erro |
| `limite` | inteiro | Não | Quantas peças devolver. Padrão 10, máximo 50, mínimo 1 |

**Saída** (200 OK):

| Campo | Descrição |
|---|---|
| `recomendacao_id` | Identificador único da recomendação (muda a cada chamada) |
| `estrategia` | Estratégia usada. No mockup é sempre `"cold_start"`, pois não há histórico de comprador |
| `contexto` | O mesmo valor recebido |
| `gerado_em` | Data e hora da geração, em UTC (muda a cada chamada) |
| `itens` | Lista ordenada de peças |
| `itens[].peca_id` | Identificador da peça no catálogo |
| `itens[].posicao` | Posição na lista, a partir de 1 |
| `itens[].pontuacao` | Pontuação de 0 a 1 |
| `itens[].criterios` | O que contribuiu para a peça entrar: `"similaridade"` e/ou `"popularidade"` |

**Erros:** campo obrigatório ausente, tipo inválido, `contexto` fora dos valores permitidos ou `limite` menor que 1 retornam **400**, indicando o campo com problema (formato padrão do BentoML).

</details>

<details>
<summary><b>Apêndice C: como a recomendação funciona</b></summary>

Regra da AV1 (`design.md`, seções 4.1 e 4.2):

1. **Filtra** as peças esgotadas (`estoque` 0) e despublicadas, na função `listar_pecas_disponiveis`. O `service.py` também tira a própria peça de referência.
2. **Popularidade** de cada peça, no `service.py`: `ln(1 + 5 × vendas + visualizações) ÷ ln(1 + maior valor entre as peças à venda)`, de 0 a 1.
3. **Similaridade** com a peça de referência, no `service.py`: 1,0 (mesma técnica e mesmo polo), 0,7 (mesma técnica, outro polo) ou 0.
4. **Pontuação:** com peça de referência, `0,7 × similaridade + 0,3 × popularidade`; sem referência, só a popularidade.
5. **Ordena** primeiro pelo grupo de similaridade e, dentro de cada grupo, pela pontuação.
6. **Corta** a lista no `limite` pedido.

</details>

<details>
<summary><b>Apêndice D: tabela RF → código</b></summary>

| Requisito da AV1 | Situação no mockup | Onde |
|---|---|---|
| **RF-01** Similaridade (técnica e polo) | ✅ Implementado | `buscar_peca` (`acesso_dados.py`) e `calcular_similaridade` (`service.py`) |
| **RF-02** Popularidade | ✅ Implementado (contagens dos últimos 30 dias simuladas no catálogo) | `calcular_popularidades` (`service.py`) |
| **RF-03** Histórico do comprador | ❌ Fora do escopo (trabalho futuro) | — |
| **RF-04** Cold start | 🟡 Parcial: sem histórico, toda resposta usa a estratégia `cold_start` | Método `recomendar` (`service.py`) |
| **RF-05** Exclusão de peças indisponíveis | ✅ Implementado (catálogo lido a cada chamada) | `listar_pecas_disponiveis` (`acesso_dados.py`) |
| **RF-06** Quantidade configurável | ✅ Implementado (padrão 10, máximo 50) | Campo `limite` de `POST /v1/recomendacoes` |
| **RF-07** Interface de integração | ✅ Implementado | `POST /v1/recomendacoes` |
| **RF-08** Registro das recomendações | ❌ Fora do escopo | — |
| **RF-09** Registro de interações | ❌ Fora do escopo (trabalho futuro) | — |
| **RNF-01 a RNF-05** | ❌ Fora do escopo do mockup | — |

</details>

<details>
<summary><b>Apêndice E: diferenças em relação à AV1</b></summary>

- **POST em vez de GET:** na AV1 o endpoint foi especificado como `GET` com parâmetros na URL. No mockup é `POST` com corpo JSON, o padrão do BentoML. Os campos são os mesmos.
- **`comprador_id`:** o campo é aceito, mas ignorado, porque o mockup não guarda histórico. Por isso a estratégia é sempre `cold_start`.
- **Dados:** o catálogo é um arquivo JSON, sem banco de dados. As vendas e visualizações são números fixos que simulam o job periódico de popularidade do design.
- **Régua da popularidade:** na AV1, a popularidade é comparada com a peça mais procurada do catálogo inteiro. No mockup, a comparação é com a mais procurada entre as peças à venda, porque o `service.py` só recebe as peças disponíveis da camada de acesso. A ordem das recomendações é a mesma; só os valores das pontuações mudam.
- **Catálogo inacessível:** a RF-05 pede um erro de indisponibilidade quando o catálogo não pode ser lido. O mockup não trata esse caso: se o arquivo sumir, a API responde com erro 500.
- **Erros:** seguem o formato padrão do BentoML, e não o formato `{"erro": {...}}` do design.

</details>

## Créditos

Estrutura inspirada no repositório de referência da disciplina, [lgallindo/recomendador-bentoml](https://github.com/lgallindo/recomendador-bentoml).
