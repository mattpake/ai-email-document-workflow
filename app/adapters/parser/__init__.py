from app.adapters.parser.local_parser import LocalParserAdapter
# from app.adapters.parser.azure_document_intelligence import AzureDocumentIntelligenceParser


def get_parser_adapter():
    # Future switch:
    # return AzureDocumentIntelligenceParser()
    return LocalParserAdapter()
