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

DEFAULT_MODEL = "openai/gpt-oss-120b"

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


def get_llm(model_name: str | None = None, api_key: str | None = None) -> ChatGroq:
    """
    Return a ChatGroq instance.

    Priority rules:
    - api_key:   caller-supplied value > GROQ_API_KEY env/secret
    - model_name: caller-supplied value > DEFAULT_MODEL
    """
    resolved_key = api_key or get_api_key("GROQ_API_KEY")
    if not resolved_key:
        raise ValueError("Groq API key is not configured.")

    resolved_model = model_name or DEFAULT_MODEL

    return ChatGroq(
        model=resolved_model,
        temperature=0,
        max_tokens=1024,
        api_key=resolved_key,
    )


# ---------------------------------------------------------------------------
# Agent builders — each accepts an llm instance so the pipeline controls it
# ---------------------------------------------------------------------------

def build_search_agent(llm: ChatGroq | None = None):
    if llm is None:
        llm = get_llm()
    return create_agent(
        model=llm,
        tools=[research],
    )


def build_scrape_agent(llm: ChatGroq | None = None):
    if llm is None:
        llm = get_llm()
    return create_agent(
        model=llm,
        tools=[web_scrape],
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
        """,
    )


# ---------------------------------------------------------------------------
# Chain builders — same approach
# ---------------------------------------------------------------------------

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


def build_writer_chain(llm: ChatGroq | None = None):
    if llm is None:
        llm = get_llm()
    return writer_prompt | llm | StrOutputParser()


def build_critic_chain(llm: ChatGroq | None = None):
    if llm is None:
        llm = get_llm()
    return critic_prompt | llm | StrOutputParser()


# ---------------------------------------------------------------------------
# Module-level defaults — kept so any external code that imported these
# directly continues to work without changes.
# ---------------------------------------------------------------------------

writer_chain = build_writer_chain()
critic_chain = build_critic_chain()
