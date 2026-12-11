import time
from typing import Callable

from agents import (
    get_llm,
    build_search_agent,
    build_scrape_agent,
    build_writer_chain,
    build_critic_chain,
)


def run_research_pipeline(
    topic: str,
    on_step: Callable[[int], None] | None = None,
    model_name: str | None = None,
    api_key: str | None = None,
) -> dict:
    """
    Four-step research pipeline with performance tracking.

    Returns:
        A dictionary with:
        - search_result, scraped_content, final_report, critic_report (original)
        - performance: {
            total_time_sec,
            steps: [{name, time_sec, tokens_in, tokens_out}],
            total_tokens,
            estimated_cost_usd
          }
    """

    def update_step(step: int) -> None:
        if on_step:
            on_step(step)

    # Build LLM once — reused by all agents and chains
    llm = get_llm(model_name=model_name, api_key=api_key)

    state = {}
    performance = {
        "steps": [],
        "total_tokens": 0,
        "estimated_cost_usd": 0.0,
    }

    pipeline_start = time.time()

    # ---------------------------------------------------------------------------
    # Step 1: Search agent
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 50)
    print("Step 1 : Research agent is working ...")
    print("=" * 50 + "\n")
    update_step(0)

    step_start = time.time()
    search_agent = build_search_agent(llm)
    search_result = search_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Research about {topic} and provide reliable information along with desired output titles, snippets, urls and summary in 2 lines.",
                )
            ]
        }
    )
    state["search_result"] = search_result["messages"][-1].content
    step_time = time.time() - step_start

    # Extract token usage if available
    tokens_in, tokens_out = _extract_tokens(search_result)
    performance["steps"].append(
        {
            "name": "Search Agent",
            "time_sec": round(step_time, 2),
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
        }
    )

    print("\n search result", state["search_result"])

    # ---------------------------------------------------------------------------
    # Step 2: Reader agent
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 50)
    print("Step 2 : Reader agent is scraping top resources ...")
    print("=" * 50 + "\n")
    update_step(1)

    step_start = time.time()
    reader_agent = build_scrape_agent(llm)
    reader_result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"""
         Research topic: {topic}

         Select the top two relevant URLs from these results
         and scrape them using your tool.

         Research Results:
         {state['search_result'][:800]}
         """,
                )
            ]
        }
    )

    state["scraped_content"] = reader_result["messages"][-1].content
    step_time = time.time() - step_start

    tokens_in, tokens_out = _extract_tokens(reader_result)
    performance["steps"].append(
        {
            "name": "Reader Agent",
            "time_sec": round(step_time, 2),
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
        }
    )

    print("\n scraped content \n", state["scraped_content"])

    # ---------------------------------------------------------------------------
    # Step 3: Writer chain
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 50)
    print("Step 3 : Writer chain is generating the final report ...")
    print("=" * 50 + "\n")
    update_step(2)

    step_start = time.time()
    research_combined = f"Research Result:\n{state['search_result']}\n\nScraped Content:\n{state['scraped_content']}"

    writer_chain = build_writer_chain(llm)
    state["final_report"] = writer_chain.invoke(
        {"topic": topic, "research": research_combined}
    )
    step_time = time.time() - step_start

    # Writer chain: estimate tokens (no metadata from StrOutputParser)
    performance["steps"].append(
        {
            "name": "Writer Chain",
            "time_sec": round(step_time, 2),
            "tokens_in": 0,
            "tokens_out": 0,
        }
    )

    print("\n final report \n", state["final_report"])

    # ---------------------------------------------------------------------------
    # Step 4: Critic chain
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 50)
    print("Step 4 : Critic chain is reviewing the final report ...")
    print("=" * 50 + "\n")
    update_step(3)

    step_start = time.time()
    critic_chain = build_critic_chain(llm)
    state["critic_report"] = critic_chain.invoke({"report": state["final_report"]})
    step_time = time.time() - step_start

    performance["steps"].append(
        {
            "name": "Critic Chain",
            "time_sec": round(step_time, 2),
            "tokens_in": 0,
            "tokens_out": 0,
        }
    )

    print("\n critic report \n", state["critic_report"])

    # ---------------------------------------------------------------------------
    # Compute totals
    # ---------------------------------------------------------------------------
    pipeline_end = time.time()
    performance["total_time_sec"] = round(pipeline_end - pipeline_start, 2)

    total_tokens = sum(
        step["tokens_in"] + step["tokens_out"] for step in performance["steps"]
    )
    performance["total_tokens"] = total_tokens

    # Cost estimate: Groq pricing (approximate, may vary by model)
    # For demonstration: $0.0001 per 1K tokens (input + output combined)
    performance["estimated_cost_usd"] = round(total_tokens / 1000 * 0.0001, 6)

    state["performance"] = performance
    return state


def _extract_tokens(result: dict) -> tuple[int, int]:
    """
    Attempt to extract token counts from agent invoke result.

    LangChain structures vary; check usage_metadata in the AIMessage.
    Returns (tokens_in, tokens_out) as integers. If unavailable, returns (0, 0).
    """
    try:
        messages = result.get("messages", [])
        if not messages:
            return (0, 0)
        last_msg = messages[-1]
        usage = getattr(last_msg, "usage_metadata", None)
        if usage is None:
            return (0, 0)
        # usage_metadata may be a plain dict or an object with attributes
        if isinstance(usage, dict):
            tokens_in = int(usage.get("input_tokens", 0))
            tokens_out = int(usage.get("output_tokens", 0))
        else:
            tokens_in = int(getattr(usage, "input_tokens", 0))
            tokens_out = int(getattr(usage, "output_tokens", 0))
        return (tokens_in, tokens_out)
    except Exception:
        return (0, 0)


# when run this file directly it will ask for topic and run the research pipeline
if __name__ == "__main__":
    topic = input("Enter the research topic: ")
    run_research_pipeline(topic)
