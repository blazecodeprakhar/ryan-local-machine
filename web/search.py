"""
JARVIS Web Search - Internet search functionality
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger("WebSearch")

try:
    from duckduckgo_search import DDGS
    SEARCH_AVAILABLE = True
except ImportError:
    try:
        from ddgs import DDGS
        SEARCH_AVAILABLE = True
    except ImportError:
        SEARCH_AVAILABLE = False
        logger.warning("DuckDuckGo search not available. Install with: pip install ddgs")


class WebSearch:
    """Web search using DuckDuckGo"""
    
    def __init__(self):
        """Initialize web search"""
        if SEARCH_AVAILABLE:
            self.ddgs = DDGS()
            logger.info("Web search initialized")
        else:
            self.ddgs = None
            logger.warning("Web search unavailable")
    
    def search(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search the web
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        if not self.ddgs:
            logger.error("Search engine not available")
            return []
        
        try:
            results = list(self.ddgs.text(query, max_results=max_results))
            logger.info(f"Search completed: {len(results)} results for '{query}'")
            return results
            
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def get_summary(self, query: str) -> str:
        """
        Get a summary of search results
        
        Args:
            query: Search query
            
        Returns:
            Formatted summary string
        """
        results = self.search(query, max_results=3)
        
        if not results:
            return "No search results found."
        
        summary = f"Search results for '{query}':\n\n"
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No title')
            snippet = result.get('body', 'No description')
            summary += f"{i}. {title}\n   {snippet}\n\n"
        
        return summary.strip()
