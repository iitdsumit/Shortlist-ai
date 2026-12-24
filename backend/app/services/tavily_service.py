import os
import logging

from dotenv import load_dotenv
from tavily import TavilyClient

from app.services.search_queries import SEARCH_CATEGORIES, RECENT_JOB_TIME_RANGE

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("TAVILY_API_KEY")

client = TavilyClient(api_key=API_KEY) if API_KEY else None


def search_jobs(category: str, query: str):
    """
    Search the web for job opportunities using Tavily.
    """

    if client is None:
        logger.error("TAVILY_API_KEY is missing.")
        return []

    try:
        search_params = {
            "search_depth": "basic",
            "max_results": 10,
            "include_answer": False,
        }

        if category == "recent_jobs":
            search_params["time_range"] = RECENT_JOB_TIME_RANGE

        response = client.search(query=query, **search_params)

        results = response.get("results", [])

        jobs = []

        for result in results:
            jobs.append(
                {
                    "category": category,
                    "query": query,
                    "title": result.get("title"),
                    "url": result.get("url"),
                    "content": result.get("content"),
                    "score": result.get("score"),
                    "published_date": result.get("published_date"),
                }
            )

        return jobs

    except Exception:
        logger.exception("Tavily search failed for query: %s", query)
        return []


def search_all_job_categories():
    """
    Execute all configured job-search queries.
    """

    all_results = []

    for category, queries in SEARCH_CATEGORIES.items():

        for query in queries:

            logger.info("Searching category=%s query=%s", category, query)

            results = search_jobs(category, query)

            all_results.extend(results)

    return all_results
