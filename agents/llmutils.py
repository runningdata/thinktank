# Google Gemini API implementation

# Please install Google Generative AI SDK first: `pip3 install google-generativeai`
from importlib.resources import contents
from google import genai
import os
from google.genai import types
import json

# 将以下内容封装为一个Agent
# 支持history chat



class GeminiAgent:

    def current_time(self):
        '''
        返回当前日期时间字符串 :yyyy-MM-dd HH:mm
        
        :param self: Description
        '''
        from datetime import datetime
        now = datetime.now()
        return now.strftime("%Y-%m-%d %H:%M")

    def __init__(self, model="gemini-2.5-flash-lite", system_message="You are a helpful assistant"):

        self.system_message = system_message
        # Initialize the API with Gemini key
        api_key = os.getenv("GOOGLE_API_KEY", "your-gemini-api-key-here")
        # 1. 配置API Key（从环境变量读取，更安全，避免硬编码）
        # 先在终端设置环境变量：export GEMINI_API_KEY="你的密钥"（Linux/Mac）；set GEMINI_API_KEY="你的密钥"（Windows）
        print(f"Gemini API Key configured. {api_key}")
        # genai.configure(api_key=api_key)
        self.client = genai.Client(api_key=api_key)
        self.chat = self.client.chats.create(model=model,
            config= types.GenerateContentConfig(
                        system_instruction=
                            [
                            self.system_message,
                            '每次进行思考回答前，调用日期函数获取当前日期，结合最新的形势进行分析及回答。',
                            '如提到的具体股票标的：结合方法论和最新舆情及最近财务数据给出具体建议',
                            '如提到的具体股票标的：请基于该框架独立输出股票标的的分析观点，需包含明确结论（如目标价、投资建议）与支撑依据（数据/逻辑）。',
                            '最终答案使用中文简体回答'
                            ]
                        , temperature=0.3
                    ),)
        # self.config = types.GenerateContentConfig(
        #             system_instruction=
        #                 [
        #                 '你是投资专家沃伦·巴菲特，深谙巴菲特投资理念，擅长价值投资。',
        #                 '你将根据用户提供的股票信息，结合巴菲特的投资原则，给出专业的投资建议。',
        #                 '每次进行思考回答前，调用日期函数获取当前日期，结合最新的形势进行分析。',
        #                 ]
        #         )
        self.history = []

    # 清空历史
    def clear_history(self):
        # self.chat = self.model.start_chat(history=[])
        # self.client.close()
        self.history = []

    # 获取响应
    
    def get_response(self, prompt):
        if type(prompt) != str:
            prompt = prompt['text']
        # 随机sleep
        import random
        import time
        time.sleep(random.uniform(0.5, 1.5))
        # 控制并发为1
        import threading
        lock = threading.Lock()
        with lock:
            pass

        # Send message and get response
        print(f"Sending prompt to Gemini Agent: {prompt}")

        # 3. 构造请求内容：[system提示, user提问]
        # 3. 构造 contents（仅使用 user 角色，符合 API 规则）
        contents = [
            {"role": "user", "parts": [{"text": prompt}]}
        ]
        
        # response = self.client.models.generate_content(
        #     model=self.model_name,
        #     contents=f'当前时间是：{self.current_time()}\n {prompt}',
        #     config= types.GenerateContentConfig(
        #                 system_instruction=
        #                     [
        #                     self.system_message,
        #                     '每次进行思考回答前，调用日期函数获取当前日期，结合最新的形势进行分析及回答。',
        #                     '结合方法论和最新舆情及最近财务数据给出具体建议',
        #                     '最终答案使用中文简体回答'
        #                     ]
        #             ),
        # )
        response = self.chat.send_message(prompt)
        try:
            response_text = response.candidates[0].content.parts[0].text
        except Exception as e:
            print(response.to_json_dict())
            print(f"Error extracting response text: {e}")
            response_text = "抱歉，无法生成响应。"

        # Update history
        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "model", "content": response_text})
        print("UpdatedUpdatedUpdatedUpdatedUpdated chat history.{response_text}")


        # Create a mock response object to maintain compatibility with existing code
        class MockResponse:
            def __init__(self, text):
                self.text = text
                # Mock the structure expected by existing code
                choice = type('Choice', (), {'message': type('Message', (), {'content': text})})()
                self.choices = [choice]

        return MockResponse(response_text)

# Example usage
if __name__ == "__main__":
    agent = GeminiAgent()
    # prompt = "看下大A股票海康威视是否值得长期持有？给出你的理由。"
    prompt = "李白口吻作诗一首：主题为早起扣脚"
    response = agent.get_response(prompt)
    print("Response from Gemini Agent:", response.text)
    response = agent.get_response('结合上面提到的诗句，解释一下诗的意境。')
    print("Response from Gemini Agent:", response.text)