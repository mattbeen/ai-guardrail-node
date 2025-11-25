from langchain_litellm import ChatLiteLLM
import os

class LLMConnector:
    def __init__(self, model_str: str):
        if not model_str or model_str is None:
            raise ValueError("Parameter Error: model_str cannot be Nonen or empty. Please pass the environmental variable")

        if ";" not in model_str:
            raise ValueError("Parameter Error: model_str must contain ';' separator (e.g. ollama;qwen3-1.7b')")

        parts = model_str.split(';')
        if len(parts) != 2:
            raise ValueError("Parameter Error: model_str must have exactly 2 parts separated by ';' (e.g. ollama;qwen3-1.7b')")

        self.service_provider = parts[0]
        self.model_name = parts[1]
        self.llm_base_url= os.getenv("OLLAMA_BASE_URL",None)

        if self.service_provider.lower() == 'ollama':
            if self.llm_base_url:
                os.environ['OLLAMA_API_BASE'] = self.llm_base_url
            else:
                raise ValueError('Parameter Error: Host of Ollama is missing.')
        else:
            raise ValueError('Not Support Error: Connector only support Ollama at the moment.')

    def _generate_model_name(self):
        if self.service_provider.lower() == 'ollama':
            return f'ollama/{self.model_name.lower()}'
        else:
            raise ValueError('Not Support Error: Connector only support Ollama at the moment.')

    def get_llm_connector(self,**kwargs):
        model = self._generate_model_name()
        return ChatLiteLLM(
            model = model,
            **kwargs
        )

    def chat_completion(self, message: list, **kwargs):
        try:
            llm_connector = self.get_llm_connector(**kwargs)
            response = llm_connector.invoke(message)

            if hasattr(response, 'content'):
                content = response.content
            elif hasattr(response,'choices') and len(response.choices) > 0:
                content = response.choices[0].message.content
            else:
                return None
            
            return content
                
        except Exception as e:
            raise e