#app/agent/llm.py

from functools import lru_cache

# import provider object
from langchain_community.llms import Replicate
from langchain_core.exceptions import OutputParserException # exception if output cannot be parsed into valid format
from langchain_core.output_parsers import PydanticOutputParser # parse and validate types for output

from pydantic import BaseModel
from app.config import get_settings

settings = get_settings()

@lru_cache
def get_llm() -> Replicate:
    """
    function to return provider object
    """
    return Replicate(
        model=settings.llm_model,
        replicate_api_token=settings.replicate_api_key,
        model_kwargs={"temperature": 0.01, "max_tokens": 800},
    )


def _extract_json(text: str) -> str:
    """
    Parse json
    """
    ret_str = ''
    open_bracket = False
    close_bracket = False

    # json starts with { and ends with }.
    for c in text:
        if c == '{':
            open_bracket = True
        if c == '}':
            close_bracket = True
        if open_bracket:
            ret_str += c

        if close_bracket:
            break

    return ret_str


async def ask_structured(
        schema: type[BaseModel],
        instructions: str,
        user_input: str,
        retries: int,                 
    ) -> BaseModel:

    """
    format user input into given schema.
    """

    parser = PydanticOutputParser(pydantic_object=schema)
    prompt = (
        f"{instructions}\n\n{parser.get_format_instructions()}\n\n"
        "Reply with the JSON object only. No explanation, no markdown.\n\n"
        f"{user_input}"
    )

    error: Exception | None = None

    for _ in range(retries):
        text = await get_llm().ainvoke(prompt)

        try:
            return parser.parse(_extract_json(text))
        except OutputParserException as exc:
            error = exc

    raise error