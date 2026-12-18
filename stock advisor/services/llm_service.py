import os

from dotenv import load_dotenv

load_dotenv()


class LLMService:

    def __init__(self):

        self.provider = os.getenv(
            "LLM_PROVIDER", "openai"
        ).lower()

        self.llm = self.initialize_model()

    def initialize_model(self):

        if self.provider == "openai":

            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=os.getenv(
                    "OPENAI_MODEL", "gpt-4o-mini"
                ),
                temperature=0
            )

        elif self.provider == "watsonx":

            from langchain_ibm import ChatWatsonx

            return ChatWatsonx(
                model_id=os.getenv(
                    "WATSONX_MODEL_ID"
                ),
                url=os.getenv(
                    "WATSONX_URL"
                ),
                project_id=os.getenv(
                    "WATSONX_PROJECT_ID"
                ),
                api_key=os.getenv(
                    "WATSONX_API_KEY"
                ),
                params={
                    "temperature": 0,
                    "max_tokens": 300
                }
            )

        raise ValueError(
            f"Unsupported LLM provider: {self.provider}"
        )

    def invoke(self, messages):

        return self.llm.invoke(messages)