"""
Testes automatizados para validação de prompts.
"""
import re
import pytest
import yaml
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.utils import load_yaml, validate_prompt_structure

PROMPT_FILE = Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"


def load_prompts(file_path: str):
    """Carrega o prompt do arquivo YAML (retorna o dict do primeiro prompt do arquivo)."""
    data = load_yaml(str(file_path))
    assert data, f"Não foi possível carregar {file_path}"
    return next(iter(data.values()))


@pytest.fixture(scope="module")
def prompt():
    return load_prompts(PROMPT_FILE)


class TestPrompts:
    def test_prompt_has_system_prompt(self, prompt):
        """Verifica se o campo 'system_prompt' existe e não está vazio."""
        assert "system_prompt" in prompt
        assert isinstance(prompt["system_prompt"], str)
        assert prompt["system_prompt"].strip()

    def test_prompt_has_role_definition(self, prompt):
        """Verifica se o prompt define uma persona (ex: "Você é um Product Manager")."""
        text = prompt["system_prompt"]
        assert re.search(r"Você é (um|uma)\b", text), "Persona não definida"

    def test_prompt_mentions_format(self, prompt):
        """Verifica se o prompt exige formato Markdown ou User Story padrão."""
        text = prompt["system_prompt"]
        assert "Markdown" in text or "Como um" in text
        assert "Como um" in text and "eu quero" in text and "para que eu possa" in text

    def test_prompt_has_few_shot_examples(self, prompt):
        """Verifica se o prompt contém exemplos de entrada/saída (técnica Few-shot)."""
        text = prompt["system_prompt"]
        assert len(re.findall(r"<exemplo>", text)) >= 2, "Menos de 2 exemplos"
        assert "Relato:" in text and "Resposta:" in text

    def test_prompt_no_todos(self, prompt):
        """Garante que você não esqueceu nenhum `[TODO]` no texto."""
        full = yaml.safe_dump(prompt, allow_unicode=True)
        assert "[TODO]" not in full
        assert "TODO" not in full.upper().replace("TODOS", "")

    def test_minimum_techniques(self, prompt):
        """Verifica (através dos metadados do yaml) se pelo menos 2 técnicas foram listadas."""
        techniques = prompt.get("techniques_applied", [])
        assert len(techniques) >= 2, f"Mínimo 2 técnicas, encontradas: {len(techniques)}"

    def test_prompt_structure_valid(self, prompt):
        """Valida a estrutura geral com o utilitário do projeto."""
        is_valid, errors = validate_prompt_structure(prompt)
        assert is_valid, errors


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])