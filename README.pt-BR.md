![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · **Português (Brasil)** · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

O AxiomWorks ajuda você a escrever no Codex instruções que o leitor consegue seguir e que a equipe de revisão pode conferir com base no código-fonte, nas especificações de hardware e nos objetivos de aprendizagem. Use-o em projetos de software, hardware, ensino de robótica, APIs e SDKs.

Esta versão de desenvolvimento é executada a partir da pasta local `axiomworks`. Para os exemplos offline, basta ter o Python 3.11 ou superior e a biblioteca padrão. Você pode testá-los sem conta nem credenciais.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## Experimente no repositório

Execute os comandos na raiz do repositório. O exemplo usa um SDK fictício para sensores.

```sh
python tools/aw.py doctor
python tools/aw.py plan "Conferir a primeira leitura no guia de início rápido do SDK" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` verifica o ambiente. `plan` gera localmente o plano de trabalho de um capítulo. Para começar a execução, passe o plano e os materiais ao Codex. Depois de executar `demo`, abra `output/demo/review.html` para conferir a página de revisão. `verify` executa as verificações do repositório.

`demo` sempre lê o [relatório de exemplo do Kestrel](examples/review.json). Selecione um problema, adicione uma nota e clique em **Exportar decisões** (导出决策) para salvar um arquivo JSON.

![Tela de revisão offline em chinês](assets/review.png)

**Exemplos locais** · [Teste de frequência](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [Componentes bilíngues](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [Guia de manutenção](CONTRIBUTING.md)

## Escolha um cenário

| Cenário | Exemplo de pedido em uma nova tarefa do Codex |
| --- | --- |
| **S1** Criar do zero | `$axiomworks Prepare uma aula prática com base na especificação do sensor simulado. Inclua uma leitura esperada e um exercício sobre falha de conexão.` |
| **S2** Ampliar uma linha de produtos | `$axiomworks Compare as duas versões da placa didática. Agrupe as etapas em comum e identifique o adaptador necessário para a versão B.` |
| **S3** Melhorar o material atual | `$axiomworks Confira o guia de início rápido com o código do SDK. Altere apenas a seção da primeira leitura e justifique cada correção.` |

Para revisar um exemplo específico, use `$sdk-documentation-expert Confira os caminhos de importação e o tipo de retorno na versão indicada do código-fonte. Liste as etapas que ainda precisam de testes.`

| Opção | Valores |
| --- | --- |
| Colaboração | **I** criação conjunta · **II** revisão por etapas · **III** autonomia dentro do escopo acordado |
| Pesquisa | **A** conforme a necessidade · **B** fontes representativas · **C** pesquisa aprofundada |
| Evidência técnica | **T1** documentos · **T2** código-fonte · **T3** entregas e validações autorizadas |
| Redação | **W1** formatar · **W2** aprimorar o texto · **W3** detalhar · **W4** reestruturar · **W5** pesquisar e desenvolver do zero |
| Recursos visuais | **V1** anotações · **V2** desenhos técnicos · **V3** animação · **V4** interação · **V5** simulação |

## Como a equipe trabalha

A habilidade principal `$axiomworks` (CORE) seleciona as habilidades necessárias entre 18 especialidades distribuídas em seis grupos. A equipe tem 16 funções, com A00 na coordenação e A01-A15 nas especialidades. A14 testa os passos do ponto de vista do leitor e A15 faz a revisão final. A quantidade de funções em execução simultânea depende do ambiente.

| Grupo | Resultado típico |
| --- | --- |
| A · Pesquisa | Relação entre fontes, versões e afirmações do texto |
| B · Engenharia | Assinaturas de funções, interfaces e restrições de hardware verificadas |
| C · Redação e ensino | Procedimentos, exercícios e resultados esperados |
| D · Diagramas e interfaces | Diagramas com anotações ou uma explicação interativa |
| E · Qualidade | Registro do teste de leitura e itens que precisam de nova verificação |
| F · Conhecimento, entrega e relatórios | Arquivos aprovados, resumo das mudanças e registro para a base de conhecimento |

## Instale no Codex

### Teste em um ambiente isolado

Confira os caminhos propostos, instale em uma pasta separada e verifique o estado da instalação.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

Depois da instalação individual completa, os dois grupos devem aparecer com zero conflitos.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

Teste as operações a seguir separadamente. Para restaurar a instalação, é preciso ter uma versão anterior disponível. Se a versão e o conteúdo forem os mesmos, repetir `upgrade` não cria outro ponto de restauração.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### Instalação pessoal

Sem `--home`, o instalador usa a pasta pessoal do usuário atual. Por padrão, instala 19 habilidades em `~/.agents/skills/` e 15 funções especializadas em `~/.codex/agents/`. Revise o plano antes de instalar.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### Instalação como plugin local

Escolha um único método para instalar as habilidades. Em uma versão do Codex CLI compatível com plugins, registre o [catálogo local](.agents/plugins/marketplace.json), instale o plugin e adicione as funções separadamente.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

Para habilidades instaladas individualmente, use `$axiomworks` ou `$sdk-documentation-expert`. No plugin, procure **AxiomWorks** no seletor ou use `$axiomworks:axiomworks` ou `$axiomworks:sdk-documentation-expert`.

## Inicie sua primeira tarefa

Abra uma nova tarefa no Codex. Informe os caminhos dos arquivos de entrada, a versão do produto, o público, as alterações permitidas e um resultado que possa ser verificado. O exemplo usa a habilidade instalada individualmente.

> $axiomworks Compare as duas versões de examples/mica/request.md. Explique por que uma leitura é dez vezes maior que a outra e me dê um comando para verificar a correção.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## Aceite e registro na base de conhecimento

1. Peça a A14 que siga as instruções em um ambiente limpo. Registre o ambiente, o resultado esperado, o resultado observado e as evidências de cada teste.
2. A15 verifica conflitos de versão e pendências. Após as correções, execute novamente os exemplos afetados e `python tools/aw.py verify`. O exercício offline usa dados de exemplo. Registre os testes com equipamentos reais à parte.
3. Guarde os documentos aprovados com as fontes, o registro dos testes e a versão. O SiYuan é opcional. A pessoa responsável habilita o acesso, confere o destino e as permissões e compara o conteúdo salvo com o original. A gravação e a publicação exigem autorização.

## Atualização, restauração e desinstalação

Confira `status` antes de alterar a instalação. Para atualizar, abra a pasta do código da versão desejada, confira `plan` e execute `upgrade`. Use `rollback` para restaurar a versão anterior ou `uninstall` para desinstalar. Execute apenas o comando necessário.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

Após cada mudança, confira `status` e abra uma nova tarefa no Codex. Para atualizar o plugin, atualize a origem local no Codex e reinstale o plugin. Para removê-lo, use `codex plugin remove axiomworks@axiomworks-local`. Acrescente `--only agents` ao gerenciar as funções instaladas separadamente.
