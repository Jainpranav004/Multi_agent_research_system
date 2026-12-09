from agents import build_search_agent, build_scrape_agent, writer_chain, critic_chain

def run_research_pipeline(topic : str) -> str:
    state = {}

    print("\n" + "="*50)
    print("Step 1 : Research agent is working ...")
    print("="*50 + "\n")

    search_agent = build_search_agent()
    search_agent.invoke()
