from app.adapters.ai.mock_ai import MockAIAdapter
# from app.adapters.ai.azure_openai_agent import AzureOpenAIAgentAdapter


def get_ai_adapter():
    # Future switch:
    # return AzureOpenAIAgentAdapter()
    return MockAIAdapter()
