# Comandos do sistema

Todo comando começa com o prefixo configurado em `command_prefix` (atualmente `;`) e é finalizado com **espaço** (alguns exigem **dois espaços seguidos** — indicado abaixo).

---

## `;tarde`

**Tipo:** texto fixo

Digite:

```text
;tarde 
```

Expande para:

```text
Boa tarde! Tudo bem?
```

---

## `;dia`

**Tipo:** texto fixo

Digite:

```text
;dia 
```

Expande para:

```text
Bom dia! Tudo bem?
```

---

## `;despedida`

**Tipo:** texto fixo

Digite:

```text
;despedida 
```

Expande para a mensagem de encerramento configurada (assinatura).

---

## `;cliente`

**Tipo:** consulta (lookup)

Busca um cliente já cadastrado e cola os dados dele.

Digite:

```text
;cliente <nome, código ou parte deles> 
```

Exemplo:

```text
;cliente empresa teste 
```

Expande para:

```text
Cliente: Empresa Teste LTDA
Código: 002
CNPJ: 98.765.432/0001-10
```

**Busca parcial:** não precisa digitar o nome inteiro nem idêntico. Também dá pra buscar por **código**. Ex.: `;cliente empresa `, `;cliente teste ` ou `;cliente 002 ` encontram o mesmo cliente acima. O comando dispara automaticamente assim que o texto digitado identifica **exatamente um** cliente; se bater em mais de um, ele espera você digitar mais para desempatar.

**Acentos:** a busca ignora acentos dos dois lados e tolera o problema comum de teclado em que o acento sai "solto" (ex.: `escrit´orio` em vez de compor `escritório`).

---

## `;editar-cliente`

**Tipo:** consulta (lookup) — igual ao `;cliente`, usado para abrir os dados de um cliente **antes de editar**

Funciona exatamente como `;cliente` (mesma busca parcial, mesma tolerância a acento). Use este quando a intenção for corrigir/atualizar o cliente em seguida (veja o fluxo do `;salvar-cliente` abaixo).

```text
;editar-cliente <nome, código ou parte deles> 
```

---

## `;salvar-cliente`

**Tipo:** salvar via área de transferência

Não recebe parâmetros digitados — ele lê o que estiver **copiado** (Ctrl+C) na área de transferência.

**Fluxo completo para atualizar um cliente:**

1. `;editar-cliente <nome> ` → cola o modelo (`Cliente:` / `Código:` / `CNPJ:`) no campo onde você está digitando.
2. Edite o texto colado diretamente ali (corrija o CNPJ, o nome, o código, etc).
3. Selecione o bloco editado e copie (**Ctrl+C**).
4. Digite:

```text
;salvar-cliente 
```

O programa lê o texto copiado, reconhece as linhas `Cliente:`, `Código:` e `CNPJ:` e **atualiza o cliente original** — mesmo que você tenha alterado o nome, ele renomeia o registro em vez de criar um duplicado.

---

## `;novo-cliente`, `;novo-comando` e `;editar-comando`: colado ou digitado

Esses três comandos aceitam os dados de três formas:

**A) Copiar antes e digitar só o nome do comando.** Copie o texto no formato esperado (veja cada comando abaixo) de onde quiser (planilha, sistema interno, outro documento, etc.), digite **só o nome do comando** (ex.: `;novo-cliente `) e pronto — o programa lê direto o que está na área de transferência no momento em que você termina de digitar o nome do comando.

**B) Digitar o comando e colar (Ctrl+V) o resto — o jeito mais natural.** Digite `;novo-cliente ` e cole (Ctrl+V) o texto ali mesmo, como colaria em qualquer lugar, depois finalize com **dois espaços seguidos**. O programa reconhece o Ctrl+V e busca o conteúdo real da área de transferência naquele momento (veja a nota técnica abaixo do porquê isso é necessário).

**C) Tudo digitado.** Digite os mesmos campos na mesma linha do comando, sem colar nada, e finalize com **dois espaços seguidos**. Se a área de transferência não tiver nada no formato esperado, o programa cai automaticamente nesse modo.

> **Nota técnica:** quando você usa Ctrl+V, o Windows insere o conteúdo colado diretamente no aplicativo — o teclado físico não participa disso, e o hook global de teclado (como este programa enxerga o que você digita) só veria as teclas `Ctrl` e `V`, nunca o conteúdo colado em si. Por isso o programa trata especificamente o Ctrl+V: ao detectá-lo, ele busca o texto real da área de transferência naquele instante e usa como se tivesse sido digitado.

> **Para abandonar um comando no meio (colado ou digitado):** digite o prefixo (`;`) de novo a qualquer momento — o buffer atual é descartado e uma nova captura começa. `Esc` e `Enter` também cancelam.

---

## `;novo-cliente`

**Tipo:** criar cliente novo

**Formato de cadastro (diferente do formato de consulta):**

```text
<código> - <nome> - CNPJ: <cnpj>
```

Exemplo:

```text
1191-03550 - Drogarias Guarulhos - Loja 05 - CNPJ: 28.024.984/0002-40
```

**Colado:** copie a linha acima e digite:

```text
;novo-cliente 
```

**Digitado:**

```text
;novo-cliente 1191-03550 - Drogarias Guarulhos - Loja 05 - CNPJ: 28.024.984/0002-40  
```

(finalize com dois espaços seguidos)

Resultado colado no texto:

```text
Cliente adicionado: 1191-03550 - Drogarias Guarulhos - Loja 05 - CNPJ: 28.024.984/0002-40
```

O nome pode conter hífens (ex.: "Drogarias Guarulhos - Loja 05") — o programa reconhece o código antes do primeiro `-` e o CNPJ depois do rótulo `CNPJ:`, então tudo que sobra no meio vira o nome.

**Importante:** esse formato vale só para **cadastrar**. Ao **consultar** (`;cliente`/`;editar-cliente`), o resultado continua no formato Nome/Código/CNPJ de sempre:

```text
Cliente: Drogarias Guarulhos - Loja 05
Código: 1191-03550
CNPJ: 28.024.984/0002-40
```

E o registro fica disponível para consultas futuras via `;cliente drogarias ` (ou `;cliente 1191-03550 `, ou qualquer trecho que identifique só esse cliente).

---

## `;novo-comando`

**Tipo:** criar comando de texto novo

Cria um novo comando de texto fixo (como `;tarde`, `;dia`, `;despedida`), sem precisar editar o `config.json` manualmente.

**Colado:** copie `gatilho, texto do comando` e digite:

```text
;novo-comando 
```

**Digitado:**

```text
;novo-comando <gatilho>, <texto do comando>  
```

Exemplo (digitado):

```text
;novo-comando obrigado, Muito obrigado pelo contato!  
```

Cria o comando `;obrigado`, que a partir de então expande para "Muito obrigado pelo contato!".

---

## `;editar-comando`

**Tipo:** editar texto de um comando existente

Atualiza o texto de um comando de texto (`type: "text"`) já existente — o mesmo tipo que `;novo-comando` cria e que `;tarde`, `;dia`, `;despedida` já usam. Não cria um comando novo: se o gatilho informado não existir, ele avisa em vez de criar.

**Colado:** copie `gatilho, novo texto` e digite:

```text
;editar-comando 
```

**Digitado:**

```text
;editar-comando <gatilho>, <novo texto>  
```

Exemplo (digitado):

```text
;editar-comando tarde, Boa tarde! Como posso ajudar?  
```

Resultado colado no texto:

```text
Comando ';tarde' atualizado.
```

A partir de então, `;tarde ` expande para o novo texto.

Se o gatilho não existir:

```text
Comando ';xyz' não encontrado.
```

Se o gatilho apontar para um comando que não é de texto simples (ex.: `;cliente`, que é uma consulta), ele recusa a edição em vez de corromper o comando:

```text
Comando ';cliente' não pode ser editado por aqui (tipo 'lookup').
```

---

## Resumo rápido

| Comando | O que faz | Colado | Digitado |
|---|---|---|---|
| `;tarde`, `;dia`, `;despedida` | texto fixo | — | 1 espaço |
| `;cliente <nome/código>` | consulta dados do cliente (busca parcial) | — | 1 espaço |
| `;editar-cliente <nome/código>` | consulta dados do cliente (para editar) | — | 1 espaço |
| `;salvar-cliente` | salva a edição copiada (Ctrl+C) | 1 espaço (sempre via clipboard) | — |
| `;novo-cliente` | cria cliente novo | copie `código - nome - CNPJ: cnpj` + 1 espaço | `<código> - <nome> - CNPJ: <cnpj>` + 2 espaços |
| `;novo-comando` | cria comando novo | copie `gatilho, texto` + 1 espaço | `<gatilho>, <texto>` + 2 espaços |
| `;editar-comando` | edita o texto de um comando existente | copie `gatilho, novo texto` + 1 espaço | `<gatilho>, <novo texto>` + 2 espaços |

Comandos criados por você via `;novo-comando` funcionam como qualquer comando de texto fixo — aparecem no `config.json` em `commands` e podem ser editados (via `;editar-comando`) ou removidos manualmente lá.
