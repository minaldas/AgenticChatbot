import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import json


class DisplayResultStreamlit:

    def __init__(self, usecase, graph, user_message):
        self.usecase = usecase
        self.graph = graph
        self.user_message = user_message



    def display_result_on_ui(self):

        usecase = self.usecase
        graph = self.graph
        user_message = self.user_message

        # Display user message
        with st.chat_message("user"):
            st.write(user_message)

        # AI News: Execute graph only once
        if usecase == "AI News":

            with st.spinner("Fetching and summarizing news... ⏳"):

                try:
                    result = graph.invoke({
                        "messages": [("user", user_message)]
                    })

                    # Get summary directly from graph result
                    summary = result.get("summary", "")

                    if summary:
                        with st.chat_message("assistant"):
                            st.markdown(summary)
                    else:
                        st.warning("No news summary generated.")

                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

            return

        # Other use cases: Stream graph
        for event in graph.stream({
            "messages": [("user", user_message)]
        }):

            for node_name, value in event.items():

                messages = value.get("messages", [])

                if not messages:
                    continue

                ai_response = messages[-1]

                # Basic Chatbot
                if usecase == "Basic Chatbot":

                    content = ai_response.content

                    with st.chat_message("assistant"):
                        if isinstance(content, str):
                            st.write(content)
                        else:
                            for block in content:
                                if isinstance(block, dict) and block.get("type") == "text":
                                    st.write(block.get("text", ""))

                # Chatbot with Web
                elif usecase == "Chatbot with Web":

                    if isinstance(ai_response, ToolMessage):
                        continue

                    if isinstance(ai_response, AIMessage):

                        if ai_response.tool_calls:
                            for tool in ai_response.tool_calls:
                                st.info(f"🔎 Using tool: {tool['name']}")
                            continue

                        content = ai_response.content

                        with st.chat_message("assistant"):
                            if isinstance(content, str):
                                st.write(content)
                            else:
                                for block in content:
                                    if isinstance(block, dict) and block.get("type") == "text":
                                        st.write(block.get("text", ""))
