from app.core.config import settings

try:
    print("Default model:", settings.ai_model)
    print("Default lexy name:", settings.default_lexy_model_name)
    print("Resolved model default:", settings.resolve_generation_model(None))
    print("Resolved phenomecloud-small:", settings.resolve_generation_model("phenomecloud-small"))
    print("Available provider models:", settings.available_models_list)
    print("Available lexy models:", settings.available_lexy_models_list)
except Exception as e:
    import traceback
    print("Error:", e)
    traceback.print_exc()
