"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull do prompt semente do desafio
3. Salva localmente em prompts/bug_to_user_story_v1.yml

DICAS DE IMPLEMENTAÇÃO:

- O pull é feito pelo cliente do LangSmith:

      from langsmith import Client
      client = Client()
      prompt = client.pull_prompt(
          "leonanluppi/bug_to_user_story_v1",
          dangerously_pull_public_prompt=True,
      )

- O parâmetro `dangerously_pull_public_prompt=True` é obrigatório sempre que o
  identificador tem dono explícito ("owner/nome"). O LangSmith bloqueia esse pull
  por padrão porque um prompt do Hub é um objeto LangChain serializado, que pode
  vir de terceiros. Aqui o prompt é o do desafio, então o risco é conhecido.

- O retorno é um ChatPromptTemplate. Para extrair o conteúdo das mensagens,
  use a serialização nativa do LangChain (`prompt.messages`, e o atributo
  `.prompt.template` de cada mensagem).

- Use `save_yaml` de utils.py para gravar o resultado no arquivo .yml.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langsmith import Client
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()


required_env_vars = ("LANGSMITH_API_KEY",
                     "USERNAME_LANGSMITH_HUB",
                     "OPENAI_API_KEY",
                     "LLM_MODEL",
                     "EVAL_MODEL",
                     )

if not check_env_vars(required_vars=required_env_vars):
    SystemExit(2)


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if OPENAI_API_KEY is None:
    print("OPENAI_API_KEY env variable doesn't exist")
    SystemExit(2)


def pull_prompts_from_langsmith():
    target_prompt = "leonanluppi/bug_to_user_story_v1"
    client = Client()
    prompt = client.pull_prompt(
        target_prompt,
        include_model=True,
        secrets={"OPENAI_API_KEY":OPENAI_API_KEY},
        dangerously_pull_public_prompt=True,
    )
    if prompt:
        return prompt
    else:
        raise ValueError(f"Unable to pull the target prompt {target_prompt}")


def main():
    """Função principal"""
    
    prompt = pull_prompts_from_langsmith()
    
    prompt_messages_check = prompt.messages[0].prompt.template
    
    initial_prompt_data = {
        "bug_to_user_story_v1": {
            "description":"Prompt para converter relatos de bugs em User Stories",
            "system_prompt":f"{prompt_messages_check}",
            "user_prmpt":"{bug_report}",
            "version":"v1",
            "created_at":"2025-01-15",
            "tags":["bug-analysis", "user-story", "product-management"],
        },
    }

    save_yaml(data=initial_prompt_data, file_path="prompts/bug_to_user_story_v1.yml")
    return


if __name__ == "__main__":
    sys.exit(main())
