# Orçamento AI

[English](README.md)

Assistente de finanças pessoais em desenvolvimento, construído com Java, Spring Boot, Spring AI, JPA e H2. O projeto demonstra regras de domínio, API REST, tool calling com LLM local e desenvolvimento de software assistido por IA.

> **Foco do portfólio:** Java 21, Spring Boot, Spring AI, Ollama, APIs REST, precisão monetária,
> idempotência e um módulo complementar Python/FastAPI para CSV, detecção de duplicidades e revisão
> humana. A suíte Java passou em **8 testes** e a suíte Python local em **4 testes**. O módulo Python
> funciona localmente; a integração produtiva com o núcleo financeiro Java continua pendente.

## Status

**MVP em desenvolvimento.** O modelo de transações e a API manual estão implementados. O assistente e o fluxo de áudio são integrações experimentais e dependem de serviços e binários locais que não são versionados.

O repositório não declara prontidão para produção nem automação contábil concluída.

## Funcionalidades implementadas

- Cadastro e listagem de receitas e despesas.
- Cálculo de saldo com `BigDecimal`.
- Validação centralizada de descrição, valor positivo, tipo, categoria e data não futura.
- Endpoints REST para transações e saldo.
- Ferramentas Spring AI para registrar transação, consultar saldo e listar movimentações.
- Persistência local com H2.
- Fluxo experimental de áudio com FFmpeg, Whisper.cpp e Piper TTS.
- Interface de demonstração em `src/main/resources/static/`.

## Execução

Requer JDK 21, pois o Maven está configurado para essa versão:

```powershell
.\mvnw.cmd test
.\mvnw.cmd spring-boot:run
```

Acesse `http://localhost:8080`. O console H2 fica desabilitado por padrão; para inspeção local:

```powershell
$env:ORCAMENTO_H2_CONSOLE = "true"
.\mvnw.cmd spring-boot:run
```

Configurações principais: `ORCAMENTO_DB_PATH`, `ORCAMENTO_DDL_AUTO`, `ORCAMENTO_H2_CONSOLE`, `OLLAMA_BASE_URL`, `OLLAMA_CHAT_MODEL` e os limites `AUDIO_MAX_*`.

## Testes

`TransacaoServiceTest` verifica normalização monetária, saldo, campos obrigatórios, casas decimais, datas futuras e replay/conflito de chave de idempotência sem depender de Ollama. Em 07/12/2026, a build oficial com Java 21 passou nos 8 testes.

## Módulo complementar Python/FastAPI

O módulo local em `integrations/python-fastapi` é um importador opcional de extratos CSV e serviço de conciliação. Ele valida e normaliza linhas, detecta candidatas a duplicidade por fingerprint de transação, sugere categorias e mantém registros pendentes de revisão humana. O Java continua responsável pelo domínio financeiro e pelas regras de lançamento. A suíte local passou em 4 testes com dados fictícios e SQLite em memória. Ele não substitui o núcleo Java nem é uma integração de produção.

Para reproduzir a validação Python local:

```powershell
cd integrations/python-fastapi
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest -q
```

## Desenvolvimento assistido por IA

O proprietário informa uso de OpenAI Codex, Claude Code e ChatGPT no planejamento, implementação, investigação e revisão. Os registros separam fatos confirmados de evidências que ainda precisam de revisão humana. Consulte [docs/AI_DEVELOPMENT.md](docs/AI_DEVELOPMENT.md) e [docs/CASE_STUDIES.md](docs/CASE_STUDIES.md).

## Limitações atuais

- Sem autenticação ou separação por usuário.
- O importador CSV complementar é local e separado; ainda não faz integração de produção, autenticação ou ingestão de documentos reais.
- Comandos financeiros exigem chave de idempotência; repetir a mesma chave com o mesmo payload devolve a operação original, enquanto reutilizá-la com payload diferente é rejeitado.
- Ferramentas de áudio externas não são cobertas pelos testes unitários.
- H2 é adequado para demonstração, não para um sistema financeiro de produção.

Veja [docs/ROADMAP.md](docs/ROADMAP.md).

## Autor e licença

Leonardo Alves Delfino — desenvolvedor de software júnior em transição da área técnica e industrial de eletrônica para desenvolvimento de software.

Nenhum arquivo de licença foi encontrado durante a auditoria; nenhuma licença foi escolhida em nome do autor.
