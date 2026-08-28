from langchain_mistralai import MistralAIEmbeddings
model = MistralAIEmbeddings()
print("Fields:", model.model_fields.keys() if hasattr(model, "model_fields") else model.__fields__.keys())
