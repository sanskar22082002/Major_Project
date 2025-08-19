from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from prompts.prompts import ENTITIES_PROMPT

def extract_entities(context):

    class OutputFormat(BaseModel):
        CASE_NO: str = Field(
            description="A unique alphanumeric identifier assigned by the court clerk to each legal case, ensuring precise tracking and retrieval in court records: 'CASE_NO: Case number not found!'")
        CASE_TYPE: str = Field(
            description="The classification of the legal matter (e.g., Civil, Criminal, Administrative) indicating the nature of the dispute or request.")
        CASE_STATUS: str = Field(
            description="The current phase or outcome of the case (e.g., Pending, Disposed, Dismissed, Decided), reflecting its procedural progress.")
        FILING_DATE: str = Field(
            description="The official date on which the petition or complaint was formally submitted to the court.")
        JUDGMENT_DATE: str = Field(
            description="The date when the court issued its final decision or verdict in the case.")
        COURT_NO: str = Field(
            description="The identifier (number or code) for the specific courtroom or division within the court where the case was heard.")
        COURT_NAME: str = Field(
            description="The title of the adjudicating body (e.g., Supreme Court, High Court, District Court).")
        BENCH: str = Field(
            description="The judge or panel of judges presiding over and deciding the case.")
        PETITIONER: str = Field(
            description="The individual or entity who initiates the case by filing a petition, seeking legal relief.")
        RESPONDENT: str = Field(
            description="The individual or entity against whom the petition is filed, required to respond or defend the case.")
        ADV_OF_PETITIONER: str = Field(
            description="The advocate (lawyer) legally representing the petitioner's interests in the proceedings.")
        ADV_OF_RESPONDENT: str = Field(
            description="The advocate (lawyer) legally representing the respondent.")
        PREVIOUS_CASE_CITATION: str = Field(
            description="A reference to prior case law or precedent (e.g., Roe v. Wade, 410 U.S. 113(1973)) that informed or influenced the decision.")
        PENALTY_DETAIL: str = Field(
            description="Specific information about sanctions imposed by the court, such as fines, imprisonment, or other legal penalties.")
        HEAD_NOTE: str = Field(
            description="A concise summary of the court’s key legal findings or principles, usually added by publishers and not part of the judgment itself.")

    parser = JsonOutputParser(pydantic_object=OutputFormat)

    prompt_template = PromptTemplate(
        input_variables=["context"],
        template=ENTITIES_PROMPT,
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
