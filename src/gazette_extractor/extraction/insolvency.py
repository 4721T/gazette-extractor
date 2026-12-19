"""LLM-based extraction of entities named in Insolvency Act notices."""

import re
from typing import Any

def _build_structured_llm() -> Any:
    from langchain_ollama import ChatOllama

    from gazette_extractor.config import settings
    from gazette_extractor.schemas import InsolvencyExtractionResult

    """Create the Ollama chat model lazily, so regex-only use needs no Ollama server."""
    model = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.ollama_temperature,
        num_ctx=settings.ollama_num_ctx,
    )
    return model.with_structured_output(InsolvencyExtractionResult)


def isolate_insolvency_section(combined_text: str) -> str:
    """Keep the Insolvency Act notice section and stop at the next Act's notice."""
    section_match = re.search(
        r"(GAZETTE NOTICE NO\.\s*\d+\s*THE INSOLVENCY ACT.*?)(?="
        r"GAZETTE NOTICE NO\.\s*\d+\s*THE (?!INSOLVENCY ACT)[A-Z\s]+ACT|\Z)",
        combined_text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return section_match.group(1) if section_match else combined_text


def extract_insolvency_entities(
    state: dict[str, Any], structured_llm: Any | None = None
) -> dict[str, Any]:
    """Extract insolvency entities using a local Ollama model and Pydantic schema."""
    pages_text = state.get("insolvency_pages_text", [])
    if not pages_text:
        return {"insolvency_entities": []}

    target_text = isolate_insolvency_section("\n\n".join(pages_text))
    prompt = f"""You are extracting structured information from a Kenya Gazette notice under THE INSOLVENCY ACT.

Extract every company or individual explicitly named as being subject to insolvency,
liquidation, receivership, administration, or bankruptcy proceedings.

Rules:
- Use only information explicitly supported by the notice text.
- Do not invent names, notice numbers, entity types, or proceedings.
- Include the Gazette Notice Number from the relevant notice header when available.
- Return an empty entities list if no qualifying entity is present.

Gazette notice text:
{target_text[:12000]}
"""
    from langchain_core.messages import HumanMessage
    from gazette_extractor.schemas import InsolvencyExtractionResult

    extractor = structured_llm or _build_structured_llm()
    response: InsolvencyExtractionResult = extractor.invoke([HumanMessage(content=prompt)])
    return {"insolvency_entities": [entity.model_dump() for entity in response.entities]}
