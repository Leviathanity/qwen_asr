## Qwen3-ASR vLLM 服务 API 文档

```yaml
openapi: "3.0.3"
info:
  title: Qwen3-ASR Speech-to-Text Service
  description: |
    基于 vLLM 部署的 Qwen3-ASR-1.7B-FP8 语音识别服务。
    支持 52 种语言/方言的语音转文字，含自动语言检测。
  version: "1.0.0"
  contact:
    name: Qwen3-ASR
    url: https://github.com/QwenLM/Qwen3-ASR

servers:
  - url: http://localhost:8001/v1
    description: 本地 Docker 服务

paths:
  /v1/models:
    get:
      summary: 获取可用模型列表
      operationId: listModels
      tags: [Models]
      responses:
        "200":
          description: 模型列表
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ModelList"
              example:
                object: "list"
                data:
                  - id: "Qwen3-ASR"
                    object: "model"
                    created: 1777313807
                    owned_by: "vllm"
                    root: "/model"
                    max_model_len: 4096

  /health:
    get:
      summary: 健康检查
      operationId: healthCheck
      tags: [Health]
      responses:
        "200":
          description: 服务正常

  /v1/audio/transcriptions:
    post:
      summary: 语音转文字 (推荐)
      description: |
        将音频文件转换为文字。支持 wav, mp3, flac, ogg, m4a, webm 等格式。
        自动检测语言（可手动指定以提高准确率）。
      operationId: createTranscription
      tags: [Speech-to-Text]
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              required: [file]
              properties:
                file:
                  type: string
                  format: binary
                  description: 音频文件 (wav/mp3/flac/ogg/m4a/webm)
                model:
                  type: string
                  default: "Qwen3-ASR"
                  description: 模型名称
                language:
                  type: string
                  nullable: true
                  description: |
                    音频语言代码 (ISO-639-1)，留空自动检测。
                    中文: zh, 英文: en, 日语: ja, 韩语: ko 等
                  enum:
                    - zh
                    - en
                    - ja
                    - ko
                    - yue
                    - ar
                    - de
                    - fr
                    - es
                    - pt
                    - id
                    - it
                    - ru
                    - th
                    - vi
                    - tr
                    - hi
                    - ms
                    - nl
                    - sv
                    - da
                    - fi
                    - pl
                    - cs
                    - fil
                    - fa
                    - el
                    - hu
                    - mk
                    - ro
                response_format:
                  type: string
                  default: "json"
                  description: 输出格式
                  enum: [json, text, verbose_json, srt, vtt]
                temperature:
                  type: number
                  default: 0.0
                  minimum: 0
                  maximum: 1
                  description: |
                    采样温度。0 表示确定性输出 (推荐用于 ASR)。
                prompt:
                  type: string
                  default: ""
                  description: 可选的提示文本, 用于引导模型风格或续写
      responses:
        "200":
          description: 转录成功
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/TranscriptionResponse"
              example:
                text: "牢记初心使命，汲取奋进力量。"
                usage:
                  type: "duration"
                  seconds: 8
        "400":
          description: 请求错误 (音频格式不支持/文件过大)
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ErrorResponse"
        "500":
          description: 服务器内部错误
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ErrorResponse"

  /v1/audio/translations:
    post:
      summary: 语音翻译 (转英文)
      description: 将非英语音频翻译为英文文本。
      operationId: createTranslation
      tags: [Speech-to-Text]
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              required: [file]
              properties:
                file:
                  type: string
                  format: binary
                  description: 音频文件
                model:
                  type: string
                  default: "Qwen3-ASR"
                response_format:
                  type: string
                  default: "json"
                  enum: [json, text, verbose_json, srt, vtt]
                temperature:
                  type: number
                  default: 0.0
      responses:
        "200":
          description: 翻译成功
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/TranslationResponse"

  /v1/chat/completions:
    post:
      summary: 多模态对话补全 (实验性)
      description: |
        通过 chat completion 接口进行语音识别。支持 audio_url 输入。
        **注意**: 音频转文字建议优先使用 `/v1/audio/transcriptions`。
      operationId: createChatCompletion
      tags: [Chat]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [model, messages]
              properties:
                model:
                  type: string
                  default: "Qwen3-ASR"
                messages:
                  type: array
                  items:
                    type: object
                    properties:
                      role:
                        type: string
                        enum: [user]
                      content:
                        type: array
                        items:
                          anyOf:
                            - $ref: "#/components/schemas/TextContent"
                            - $ref: "#/components/schemas/AudioUrlContent"
                temperature:
                  type: number
                  default: 0.0
                max_completion_tokens:
                  type: integer
                  default: 256
      responses:
        "200":
          description: 识别完成
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ChatCompletionResponse"

components:
  schemas:
    ModelList:
      type: object
      properties:
        object:
          type: string
          example: "list"
        data:
          type: array
          items:
            $ref: "#/components/schemas/Model"

    Model:
      type: object
      properties:
        id:
          type: string
          example: "Qwen3-ASR"
        object:
          type: string
          example: "model"
        created:
          type: integer
        owned_by:
          type: string
        max_model_len:
          type: integer
          example: 4096

    TranscriptionResponse:
      type: object
      properties:
        text:
          type: string
          description: 识别出的文字
        usage:
          type: object
          properties:
            type:
              type: string
              example: "duration"
            seconds:
              type: integer
              description: 音频时长 (秒)

    TranslationResponse:
      type: object
      properties:
        text:
          type: string
          description: 翻译后的英文文本

    TextContent:
      type: object
      properties:
        type:
          type: string
          example: "text"
        text:
          type: string

    AudioUrlContent:
      type: object
      properties:
        type:
          type: string
          example: "audio_url"
        audio_url:
          type: object
          properties:
            url:
              type: string
              format: uri
              description: 音频文件 URL (wav/mp3/flac 等)

    ChatCompletionResponse:
      type: object
      properties:
        choices:
          type: array
          items:
            type: object
            properties:
              message:
                type: object
                properties:
                  content:
                    type: string
                    description: 识别结果文本

    ErrorResponse:
      type: object
      properties:
        error:
          type: object
          properties:
            message:
              type: string
            type:
              type: string
            code:
              type: integer

tags:
  - name: Speech-to-Text
    description: 语音转文字 / 翻译
  - name: Models
    description: 模型管理
  - name: Health
    description: 服务状态
  - name: Chat
    description: 多模态对话 (实验性)
```

---

### 快速测试

**cURL**
```bash
# 语音转文字
curl -X POST http://localhost:8001/v1/audio/transcriptions \
  -F "model=Qwen3-ASR" \
  -F "language=zh" \
  -F "file=@audio.wav"

# 纯文本输出
curl -X POST http://localhost:8001/v1/audio/transcriptions \
  -F "model=Qwen3-ASR" \
  -F "file=@audio.wav" \
  -F "response_format=text"
```

**Python**
```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8001/v1", api_key="EMPTY")

# 语音转文字
with open("audio.wav", "rb") as f:
    result = client.audio.transcriptions.create(
        model="Qwen3-ASR",
        file=f,
        language="zh"
    )
print(result.text)
```
