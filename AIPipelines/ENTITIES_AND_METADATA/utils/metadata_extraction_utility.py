from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from prompts.prompts import METADATA_PROMPT


def extract_metadata(context):

    class OutputFormat(BaseModel):
        JUDGEMENT_AUTHOR: str = Field("The judge or panel of judges who wrote and signed the written decision.")
        JUDGEMENT_TYPE: str = Field(
            description="Classification of the judicial decision—e.g., final judgment(resolving the entire case), preliminary judgments, and interlocutory judgments.")
        LANGUAGE_OF_JUDGEMENT: str = Field(
            description="The language in which the court issued the judgment, determined by legal requirements or jurisdictional standards.")
        DATE_OF_HEARING: str = Field(
            description="The calendar date when the court heard the case—i.e., when evidence and arguments were presented to the court.")   
        DATE_OF_ORDER_PRONOUNCEMENT: str = Field(
            description="The date on which the court formally issued or pronounced its decision or order.")
        BENCH_COMPOSITION: str = Field(
            description="The identity and number of judges presiding over the case (e.g., single judge, three-judge bench). Indicates whether it was a bench trial (judge alone acting as fact-finder) or a multi-judge panel.")
        REFERRED_ACTS: str = Field(
            description="Statutes, laws, or legal provisions cited or relied upon by the court in reaching its decision. Includes the legal instruments the judgment references for its reasoning—e.g., sections of the Code of Criminal Procedure, statutes, or precedents.")

    parser = JsonOutputParser(pydantic_object=OutputFormat)

    prompt_template = PromptTemplate(
        input_variables=["context"],
        template=METADATA_PROMPT,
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
    return response
