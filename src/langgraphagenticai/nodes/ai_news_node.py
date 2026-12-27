from tavily import TavilyClient
from langchain_core.prompts import ChatPromptTemplate

import os

class AINewsNode:
    def __init__(self,llm):
        """
        Initialize the AINewsNode with API keys for Tavily and GROQ.
        """
        self.tavily = TavilyClient()
        self.llm = llm
        # this is used to capture various steps in this file so that later can be use for steps shown
        self.state = {}

    def fetch_news(self, state: dict) -> dict:

        frequency = state['messages'][0].content.lower()

        time_range_map = {
            'daily': 'd',
            'weekly': 'w',
            'monthly': 'm',
            'year': 'y'
        }

        days_map = {
            'daily': 1,
            'weekly': 7,
            'monthly': 30,
            'year': 366
        }

        response = self.tavily.search(
            query="Top Artificial Intelligence (AI) technology news India and globally",
            topic="news",
            time_range=time_range_map[frequency],
            include_answer="advanced",
            max_results=20,
            days=days_map[frequency]
        )

        # Store everything in LangGraph state
        state['frequency'] = frequency
        state['news_data'] = response.get('results', [])

        print("FETCH NODE:", state.keys())
        print("NEWS COUNT:", len(state['news_data']))

        return state
    


    def summarize_news(self, state: dict) -> dict:
        print("SUMMARY NODE:", state.keys())

        news_items = state['news_data']
        news_items = state['news_data']

        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """
            Summarize AI news articles into markdown format.
            For each item include:
            - Date in YYYY-MM-DD format
            - Concise summary
            - Sort news by date, latest first
            - Source URL as a link

            Use format:
            ### [Date]
            - [Summary](URL)
            """),
            ("user", "Articles:\n{articles}")
        ])

        articles_str = "\n\n".join([
            f"Content: {item.get('content', '')}\n"
            f"URL: {item.get('url', '')}\n"
            f"Date: {item.get('published_date', '')}"
            for item in news_items
        ])

        prompt = prompt_template.format(articles=articles_str)

        response = self.llm.invoke(prompt)

        # Convert Gemini response into a string
        content = response.content

        if isinstance(content, list):
            content = "\n".join(
                block if isinstance(block, str)
                else block.get("text", "")
                for block in content
                if isinstance(block, (str, dict))
            )

        state['summary'] = content

        return state

    
    import os

    def save_result(self, state):

        frequency = state['frequency']
        summary = state['summary']

        filename = f"./AINews/{frequency}_summary.md"

        os.makedirs("./AINews", exist_ok=True)

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"# {frequency.capitalize()} AI News Summary\n\n")
            f.write(summary)

        state['filename'] = filename

        return state
