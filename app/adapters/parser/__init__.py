from app.adapters.parser.azure_document_intelligence import AzureDocumentIntelligenceParser
# from app.adapters.parser.local_parser import LocalParserAdapter


def get_parser_adapter():
    return AzureDocumentIntelligenceParser()
    # return LocalParserAdapter()
