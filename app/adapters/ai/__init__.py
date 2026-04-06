from app.adapters.ai.azure_openai_agent import AzureOpenAIAgentAdapter
# from app.adapters.ai.mock_ai import MockAIAdapter


def get_ai_adapter():
    return AzureOpenAIAgentAdapter()
    # return MockAIAdapter()
