# Meeting AI Agent

Sistema de inteligência de reuniões com múltiplos agentes de I.A, integrado ao Google Calendar/Drive e ao HubSpot CRM.

Este projeto usa Python, CrewAI (orquestração), Groq LLMs (motor de inferência gratuito para os agentes), as APIs do Google Calendar/Drive e a API do HubSpot para transformar reuniões finalizadas no Google Meet em ações operacionais direto no Deal correspondente do HubSpot, automaticamente.

Depois que uma chamada no Google Meet termina, o agente verifica o Google Calendar em busca de reuniões recém-finalizadas, localiza a transcrição automática do Meet no Google Drive, processa o texto com um crew do CrewAI (3 agentes, todos rodando no Groq) para extrair resumo/riscos/tarefas/sentimento, identifica a qual Deal aquela reunião pertence (pelos participantes) e escreve uma Nota e Tarefas de acompanhamento direto nesse Deal.

---

# Funcionalidades

- Análise de reunião com múltiplos agentes (CrewAI), rodando no Groq (inferência gratuita)
- Captura automática da transcrição do Google Meet no Google Drive
- Identificação do Deal correspondente via participantes do Google Calendar
- Resumos executivos, extração de tarefas, identificação de riscos e sentimento
- Criação automática de Nota + Tarefas no Deal do HubSpot
- Saídas estruturadas com Pydantic
- Execução agendada (Agendador de Tarefas do Windows), sem upload manual
- Arquitetura modular e escalável

---

# Arquitetura

```text
Reunião no Google Meet termina
        ↓
Google Calendar (eventos recém-finalizados)
        ↓
Google Drive (transcrição do Meet)
        ↓
     CrewAI (agentes rodando no Groq)
        ↓
 ┌──────────────────┐
 │ Agente de Resumo │
 └──────────────────┘
        ↓
 ┌───────────────────┐
 │ Agente de Tarefas │
 └───────────────────┘
        ↓
 ┌──────────────────┐
 │ Agente de Riscos │
 └──────────────────┘
        ↓
Identificação do Deal no HubSpot (via e-mails dos participantes)
        ↓
Nota + Tarefas criadas no Deal
```

---

# Stack Tecnológica

- Python 3.11
- CrewAI (orquestração multi-agente)
- Groq API (motor de LLM dos agentes)
- Google Calendar API / Google Drive API
- Pydantic
- HubSpot API
- Requests
- Python Dotenv

---

# Estrutura do Projeto

```text
app/
│
├── agents/
│   ├── meeting_agent.py        # process_meeting(): executa o crew, valida com Pydantic
│   └── crew/
│       ├── agents.py            # Agentes de Resumo/Tarefas/Riscos, todos usando o LLM do Groq
│       ├── tasks.py              # Descrições de tarefa com saída em JSON estruturado, por agente
│       └── crew.py               # roda o crew e une as saídas dos 3 agentes em um resultado só
│
├── models/
│   └── meeting_response.py
│
├── services/
│   ├── google_auth.py             # credenciais OAuth para Calendar/Drive
│   ├── calendar_service.py        # busca eventos recém-finalizados
│   ├── drive_service.py           # localiza e lê a transcrição do Meet
│   ├── processed_events_store.py  # controle de duplicidade/retentativa
│   └── hubspot_service.py         # identificação do Deal, criação de Nota/Tarefa
│
├── utils/
│   └── logger.py
│
├── main.py             # demo manual com um único arquivo de transcrição
└── meeting_poller.py   # ciclo de verificação: Calendar -> Drive -> Crew -> Deal no HubSpot
```

---

# Agentes de I.A

Os três agentes rodam no mesmo LLM do Groq (`llama-3.3-70b-versatile`, gratuito), orquestrados pelo CrewAI, cada um devolvendo um fragmento de JSON estruturado que é unido no resultado final.

## Agente de Resumo

Cria o resumo executivo e avalia o sentimento geral da reunião.

## Agente de Tarefas

Identifica próximos passos e tarefas operacionais.

## Agente de Riscos

Identifica riscos, gargalos e problemas operacionais.

---

# Instalação

## Clonar o Repositório

```bash
git clone <repository_url>
cd meeting-ai
```

---

## Criar o Ambiente Virtual

```bash
py -3.11 -m venv .venv
```

---

## Ativar o Ambiente Virtual

### Windows

```bash
.venv\Scripts\activate
```

---

## Instalar Dependências

```bash
pip install -r requirements.txt
```

---

# Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto.

```env
GROK_API_KEY=sua_api_key_do_groq
HUBSPOT_ACCESS_TOKEN=seu_access_token_do_hubspot

GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json
GOOGLE_POLL_WINDOW_MINUTES=60
GOOGLE_TRANSCRIPT_MAX_RETRY_AGE_MINUTES=180
HUBSPOT_DEFAULT_TASK_DUE_DAYS=3
PROCESSED_EVENTS_DB_PATH=data/processed_events.json
LOG_LEVEL=INFO
```

---

# Configuração do Google

1. No Google Cloud Console, crie/selecione um projeto e ative a **Google Calendar API** e a **Google Drive API**.
2. Configure a tela de consentimento OAuth (Interna se for um Workspace gerenciado, ou Externa + adicione seu próprio e-mail como usuário de teste).
3. Crie um OAuth Client ID do tipo **Desktop app** e baixe como `credentials.json` na raiz do repositório (caminho configurável via `GOOGLE_CREDENTIALS_PATH`). Esse arquivo e o `token.json` gerado por ele são segredos — ambos estão no `.gitignore`.
4. Confirme que a transcrição do Google Meet está habilitada no seu Workspace e ativada por reunião (o anfitrião liga "Transcrição" na interface do Meet) — sem isso, nenhuma transcrição é gerada.
5. Execute uma vez, localmente, qualquer código que chame `google_auth.get_credentials()` para completar o consentimento interativo e gerar o `token.json`, **antes** de registrar a tarefa agendada (o Agendador de Tarefas roda sem interface, sem conseguir completar o consentimento pelo navegador).

---

# Executando o Projeto

Demo manual com um único arquivo de transcrição (não precisa de Google/HubSpot):

```bash
python -m app.main
```

Ciclo de verificação — confere o Calendar em busca de reuniões recém-finalizadas, busca a transcrição no Drive, analisa com o crew e escreve no Deal correspondente do HubSpot. Feito para rodar em um agendamento (ex: a cada 15–30 minutos via Agendador de Tarefas do Windows), não como um processo contínuo:

```bash
python -m app.meeting_poller
```

---

# Exemplo de Entrada

```text
Cliente quer implementar HubSpot.

Problemas:
- pipeline desorganizado
- SDR sem processo
- sem automação

Próximos passos:
- enviar proposta
- marcar reunião técnica

Prazo:
30 dias
```

---

# Exemplo de Saída

```text
SUMMARY:

Implementação do HubSpot para organização do pipeline e automação de processos.

TASKS:

- Analisar pipeline atual
- Desenvolver processo de SDR
- Implementar automações

RISKS:

- Pipeline desorganizado
- Falta de processo de SDR
- Falta de automação
```

---

# Integração com o HubSpot

Para cada reunião processada, o agente identifica o Contato do HubSpot pelos participantes e o Deal associado a ele, e então automaticamente:

- Cria uma Nota no Deal com o resumo, os riscos e o sentimento
- Cria uma Tarefa no Deal para cada próximo passo extraído
- Pula e registra no log a reunião (sem travar) caso nenhum Deal seja encontrado

---

# Capacidades Atuais

- Captura transcrições do Google Meet no Google Drive após o fim da chamada
- Identifica o Deal do HubSpot via participantes do Calendar
- Coordena múltiplos agentes de I.A (CrewAI) rodando no Groq
- Gera resumos executivos
- Extrai tarefas operacionais e próximos passos
- Identifica riscos e gargalos
- Cria Notas + Tarefas no Deal correspondente do HubSpot
- Valida as saídas com Pydantic
- Controle de duplicidade/retentativa para transcrições que ainda não ficaram prontas

---

# Melhorias Futuras

- Assistente de reunião em tempo real
- Análise de inteligência de Deal
- Construtor de automação de fluxos
- Backend em FastAPI
- Persistência em MongoDB
- Integração com Slack
- Dashboard
- Atualizações em tempo real no CRM
- Orquestração de fluxos de I.A

---

# Requisitos

- Python 3.11
- Private App do HubSpot
- API Key do Groq
- Projeto no Google Cloud com as APIs do Calendar e Drive ativadas

---

# Autor

Luan

Arquitetura de RevOps & Automação com I.A
