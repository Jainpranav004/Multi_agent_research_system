from typing import Callable

from agents import build_search_agent, build_scrape_agent, writer_chain, critic_chain


def run_research_pipeline(
    topic: str,
    on_step: Callable[[int], None] | None = None,
) -> dict:
    def update_step(step: int) -> None:
        if on_step:
            on_step(step)

    #state will store the reuslt of both the agents and will be used to pass the data between them
    state = {}


#Create agent creates result in dictionary format thats why we are putting the result in state dictionary to pass it to next agent which is the last index 
#format : HumanMessage..   -> AiMessage   -> HumanMessage    -> AIMessage..   so always want last index for AI Result


#Search agent
    print("\n" + "="*50)
    print("Step 1 : Research agent is working ...")
    print("="*50 + "\n")
    update_step(0)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Research about {topic} and provide reliable information along with desired output titles, snippets, urls and summary in 2 lines."  )]
    })
    state["search_result"] = search_result["messages"][-1].content   # Putting links in state for reader agent to scrape and get content from top resources
    print("\n search result" , state["search_result"])


#Reader Agent
    print("\n" + "="*50)
    print("Step 2 : Reader agent is scraping top resources ...")
    print("="*50 + "\n")
    update_step(1)

    reader_agent = build_scrape_agent()
    reader_result = reader_agent.invoke({
        "messages" : [("user" , 
            f"""
         Research topic: {topic}

         Select the top two relevant URLs from these results
         and scrape them using your tool.

         Research Results:
         {state['search_result'][:800]}
         """
        )]
    })


    state["scraped_content"] = reader_result["messages"][-1].content
    print("\n scraped content \n", state["scraped_content"])


#Writer Chain
    print("\n" + "="*50)
    print("Step 3 : Writer chain is generating the final report ...")
    print("="*50 + "\n")
    update_step(2)

    research_combined = f"Research Result:\n{state['search_result']}\n\nScraped Content:\n{state['scraped_content']}"

    state["final_report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    print("\n final report \n", state["final_report"])

#critic report
    print("\n" + "="*50)
    print("Step 4 : Critic chain is reviewing the final report ...")
    print("="*50 + "\n")
    update_step(3)

    state["critic_report"] = critic_chain.invoke({
    "report": state["final_report"]
    })
    
    # Removing this as StrOutputParser returns a string and not a dictionary, so we can directly store the result in state["critic_report"]
    # state["critic_report"] = critic_result["messages"][-1].content
    
    print("\n critic report \n", state["critic_report"])    

    return state 


#when run this file directly it will ask for topic and run the research pipeline
if __name__ == "__main__":
    topic = input("Enter the research topic: ")
    run_research_pipeline(topic)                                                      