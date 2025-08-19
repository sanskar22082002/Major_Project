from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from prompts.prompts import DOC_VALIDATION_PROMPT


def validate_docs(context):

    class OutputFormat(BaseModel):
        VALIDATION_SCORE: int = Field(
            description="An integer, 0 or 1. 0 if the document does not falls in the scope defined and 1 if the document does lie in the scope defined.")

    parser = JsonOutputParser(pydantic_object=OutputFormat)

    prompt_template = PromptTemplate(
        input_variables=["context"],
        template=DOC_VALIDATION_PROMPT,
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    llm = ChatOpenAI(
        model='gpt-4o',
        openai_api_key='',
        temperature=0.001,
        max_tokens=4096
    )

    chain = prompt_template | llm | parser
    response = chain.invoke(input={"context": context})
    return response['VALIDATION_SCORE']
