import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
load_dotenv()
from langchain_core.output_parsers import StrOutputParser
from tools import research, web_scrape
from langchain_groq import ChatGroq
import streamlit as st


load_dotenv()

def get_api_key(key_name):
    # First check local environment
    value = os.getenv(key_name)

    if value:
        return value

    # Then check Streamlit Cloud Secrets
    try:
        value = st.secrets.get(key_name)
        if value:
            return value
    except Exception as e:
        st.error(f"Secrets access error: {type(e).__name__}")

    return None


GROQ_API_KEY = get_api_key("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("Groq API key is not configured.")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    max_tokens=1024,
    api_key=GROQ_API_KEY
)

# agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools = [research],
    )

# Earlier it was simple , added system prompt as now scarping multiple urls
def build_scrape_agent():
    return create_agent(
        model = llm,
        tools = [web_scrape],
        system_prompt="""
        You are an expert web research reader.

        Your task:
        1. Read the research results provided by the user.
        2. Identify the two most relevant URLs.
        3. Call web_scrape exactly once with both URLs.
        4. Summarise the useful information extracted from each website.

        Rules:
        - Never invent URLs.
        - Do not call the tool more than once.
        - Focus on information relevant to the research topic.
        - Keep your final response concise.
        """
    )


writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. Write clear, structured and insightful reports."
    ),
    (
        "human",
        """Write a detailed research report on the topic below.

        Topic: {topic}

        Research Gathered:
        {research}

        Structure the report as:

        Introduction
        Key Findings (minimum 3 well-explained points)
        Conclusion
        Sources (list all URLs found in the research)

        Be detailed, factual and professional."""
    )
])

writer_chain = writer_prompt | llm | StrOutputParser()


critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp and constructive research critic. Be honest and specific."
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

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

        One Line Verdict: ..."""
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()