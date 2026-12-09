import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
load_dotenv()
from langchain_core.output_parsers import StructuredOutputParser
from tools import research, web_scrape
from langchain_groq import ChatGroq

load_dotenv()
llm = ChatGroq(model = "qwen/qwen3-32b", temperature=0 )

# agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools = [research],
    )

def build_scrape_agent():
    return create_agent(
        model = llm,
        tools = [web_scrape],
    )

writer_prompt = ChatPromptTemplate.from_messages([
    {
        "system": "You are an expert research writer. Write clear, structured and insightful reports.",
        "human": """Write a detailed research report on the topic below.

        Topic: {topic}

        Research Gathered:
        {research}

        Structure the report as:

        Introduction
        Key Findings (minimum 3 well-explained points)
        Conclusion
        Sources (list all URLs found in the research)
        Be detailed, factual and professional."""
    }
])

writer_chain = writer_prompt | llm | StructuredOutputParser()

critic_prompt = ChatPromptTemplate.from_messages([
    {
        "system": "You are a sharp and constructive research critic. Be honest and specific.",
        "human": """Review the research report below and evaluate it strictly.

        Report:
        {report}
        Respond in this exact format:
        Score: X/10
        Strengths:
        ...
        ...
        Areas to Improve:
        ...
        ... 
        
        One Line Verdict  : ... """
    }
])

critic_chain = critic_prompt | llm | StructuredOutputParser()



