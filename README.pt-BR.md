# Orçamento AI

[English](README.md)

Assistente de finanças pessoais em desenvolvimento, construído com Java, Spring Boot, Spring AI, JPA e H2. O projeto demonstra regras de domínio, API REST, tool calling com LLM local e desenvolvimento de software assistido por IA.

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

`TransacaoServiceTest` verifica normalização monetária, saldo, campos obrigatórios, casas decimais e datas futuras sem depender de Ollama. Nesta auditoria, 6 testes passaram com `--release 17` como validação de compatibilidade; ainda falta executar a build oficial com Java 21.

## Desenvolvimento assistido por IA

O proprietário informa uso de OpenAI Codex, Claude Code e ChatGPT no planejamento, implementação, investigação e revisão. Os registros separam fatos confirmados de evidências que ainda precisam de revisão humana. Consulte [docs/AI_DEVELOPMENT.md](docs/AI_DEVELOPMENT.md) e [docs/CASE_STUDIES.md](docs/CASE_STUDIES.md).

## Limitações atuais

- Sem autenticação ou separação por usuário.
- Sem importação CSV, conciliação ou validação humana de resultados.
- Sem chave de idempotência para comandos financeiros repetidos.
- Ferramentas de áudio externas não são cobertas pelos testes unitários.
- H2 é adequado para demonstração, não para um sistema financeiro de produção.

Veja [docs/ROADMAP.md](docs/ROADMAP.md).

## Autor e licença

Leonardo Alves Delfino — desenvolvedor de software júnior em transição da área técnica e industrial de eletrônica para desenvolvimento de software.

Nenhum arquivo de licença foi encontrado durante a auditoria; nenhuma licença foi escolhida em nome do autor.
