from langchain.tools import tool
import os
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from dotenv import load_dotenv
load_dotenv()
from rich import print

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def research(topic : str) -> str:
    """ Research about topic using Tavily API and return the reliable information along with desired output titles, snippets  , urls and summary .. Summary length should be very short and concise. IN 2 LINES """

    results = tavily.search(query=topic, max_results=5)
    out= []

    for r in results["results"]:
        out.append(
            f"Title : {r['title']},\n Content : {r['content']},\n URL : {r['url']}"
        )
    return "\n---\n".join(out);    


@tool
def web_scrape(url : str) -> str:
    """ Scrape the content of the given URL and return the text content. """
    try :

        response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"}) # heqders make it appear like uuser is interacting
        soup = BeautifulSoup(response.content, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        text_content = soup.get_text(separator="\n", strip=True)[:3000]
        return text_content

    except Exception as e :
        return f"Error occurred while scraping the URL: {str(e)}" 


