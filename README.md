# Gerenciador de Arquivo Binário com LED

Este script em Python implementa um sistema de gerenciamento para um arquivo de dados binário (`filmes.dat`), utilizando uma **Lista de Espaços Disponíveis (LED)** para reutilizar espaços de registros removidos e controlar a fragmentação.

## Funcionalidades

* **Inserção (`i`):** Adiciona novos registros, reaproveitando espaços vazios adequados da LED (estratégia *Best-Fit*).
* **Remoção (`r`):** Realiza a remoção lógica de um registro, marcando-o como removido e adicionando seu espaço à LED.
* **Busca (`b`):** Procura por um registro específico através de sua chave (ID).
* **Compactação (`-c`):** Reescreve o arquivo de dados para remover fisicamente os registros marcados como removidos e eliminar a fragmentação interna, reduzindo o tamanho do arquivo.
* **Listagem da LED (`-p`):** Exibe o estado atual da Lista de Espaços Disponíveis.

## Como Usar

O script é operado via linha de comando, utilizando flags para determinar a ação a ser executada.

### 1. Executar Operações em Lote (`-e`)

Processa um arquivo de texto contendo uma sequência de operações (inserção, remoção ou busca).

**Comando:**
```bash
python seu_script.py -e operacoes.txt
```

**Formato do `operacoes.txt`:**
Cada linha deve conter uma operação e seu parâmetro, separados por um espaço.
```
i ID|Titulo|Ano
r ID
b ID
```

### 2. Imprimir a LED (`-p`)

Mostra a lista de espaços disponíveis para reutilização.

**Comando:**
```bash
python seu_script.py -p
```

### 3. Compactar o Arquivo (`-c`)

Remove os espaços vazios e registros logicamente removidos do arquivo de dados.

**Comando:**
```bash
python seu_script.py -c