from langchain.tools import tool
import os
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from dotenv import load_dotenv
load_dotenv()
from rich import print
from concurrent.futures import ThreadPoolExecutor

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def research(topic : str) -> str:
    """ Research about topic using Tavily API and return the reliable information along with desired output titles, snippets  , urls and summary .. Summary length should be very short and concise. IN 2 LINES """

    results = tavily.search(query=topic, max_results=3)
    out= []

    for r in results["results"]:
        out.append(
            f"Title : {r['title']},\n Content : {r['content']},\n URL : {r['url']}"
        )
    return "\n---\n".join(out);    

    # results = tavily.search(
    #     query=topic,
    #     search_depth="basic",
    #     max_results=3,
    #     include_answer=False,
    #     include_raw_content=False
    # )

    # # Keep only useful information
    # filtered_results = []

    # for r in results.get("results", []):

    #     filtered_results.append({
    #         "title": r.get("title", ""),
    #         "url": r.get("url", ""),
    #         "content": r.get("content", "")[:400]
    #     })

    # return filtered_results

#-----------------------------------------------------------------------------------------
# OPTIMISATION (Introduced Concurrency) : EARLIER THIS WAS TAKING ONE URL AT A TIME CAUSING MULTIPLE TOOL CALLING AND TOKEN WASTAGE , SO PASS A LIST CONTAINING ALL URLS AT ONCE AND SCRAPE THEM IN ONE GO , THIS WILL REDUCE TOKEN USAGE AND IMPROVE PERFORMANCE

# @tool
# def web_scrape(url : str) -> str:
   
    # """ Scrape the content of the given URL and return the text content. """
    # try :

    #     response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"}) # heqders make it appear like uuser is interacting
    #     soup = BeautifulSoup(response.content, "html.parser")
    #     for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
    #         tag.decompose()

    #     text_content = soup.get_text(separator="\n", strip=True)[:1200]
    #     return text_content

    # except Exception as e :
    #     return f"Error occurred while scraping the URL: {str(e)}" 



@tool
def web_scrape(urls: list[str]) -> str:
    """
    Scrape multiple URLs concurrently.
    Accepts a list of URLs and returns the extracted content
    from each website.
    """

    if not urls:
        return "No URLs provided."

    # Limit scraping to 2 URLs
    urls = urls[:2]

    def scrape_one_url(url: str) -> str:
        try:
            response = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            return soup.get_text(separator="\n", strip=True)[:1200]
        except Exception as exc:
            return f"Error occurred while scraping the URL: {exc}"

    results = []

    with ThreadPoolExecutor(max_workers=2) as executor:

        # Execute scraping tasks concurrently
        scraped_results = executor.map(scrape_one_url, urls)

        for url, content in zip(urls, scraped_results):
            results.append(
                f"URL: {url}\nContent:\n{content}"
            )

    return "\n\n--------------------\n\n".join(results)

