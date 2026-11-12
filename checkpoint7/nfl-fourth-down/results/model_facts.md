# The models

Size is the number of parameters, the model's learned weights, in billions. Quantization is the number format the host stores the weights in, as OpenRouter names it; bf16 uses 16 bits per weight and fp8 uses 8.

| Model | Size (billions) | Active per token (billions) | Host | Quantization | Open weights | Licence |
|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | 1.24 | all | cloudflare | not stated | yes | Llama 3.2 Community License |
| llama-3.2-3b-instruct | 3.21 | all | parasail/bf16 | bf16 | yes | Llama 3.2 Community License |
| gemma-3-4b-it | 4.30 | all | deepinfra/bf16 | bf16 | yes | Gemma Terms of Use |
| qwen-2.5-7b-instruct | 7.62 | all | phala | not stated | yes | Apache 2.0 |
| command-r7b-12-2024 | 8.03 | all | cohere | not stated | yes | CC BY-NC 4.0 (no commercial use) |
| llama-3.1-8b-instruct | 8.03 | all | deepinfra/fp8 | fp8 | yes | Llama 3.1 Community License |
| ministral-8b-2512 | 8.92 | all | mistral | not stated | yes | Apache 2.0 |
| claude-opus-5.5 | not published | not published | anthropic | not stated | no | Proprietary; used through Anthropic's service |
| gpt-5.6-sol | not published | not published | openai | not stated | no | Proprietary; used through OpenAI's service |
| qwen3.5-9b | 9.65 | all | deepinfra/bf16 or parasail/bf16 | bf16 | yes | Apache 2.0 |
| granite-4.2-8b | 8.79 | all | coreweave/bf16 or deepinfra/bf16 | bf16 | yes | Apache 2.0 |
| gemma-4-26b-a4b-it | 25.81 | 3.8 | coreweave/bf16 or parasail/bf16 | bf16 | yes | Apache 2.0 |
| gpt-oss-20b | 20.91 | 3.6 | deepinfra/bf16 | bf16 | yes | Apache 2.0 |
| nemotron-3-nano-30b-a3b | 31.58 | 3.5 | nebius/fp8 | fp8 | yes | NVIDIA Nemotron Open Model License |

Parameters are the total the weights files hold. Ministral 8B's files hold 8.92 billion; Mistral's model page gives 8.4 billion for the language model and 0.4 billion for the image encoder, 8.8 in all, the figure Table 1 uses. Our prompts are text only, so the image encoder plays no part. Anthropic and OpenAI publish neither the size nor the weights of their models. Qwen3.5-9B's files, like Ministral 8B's, include an image encoder; the size given is the files' total. The Qwen3.5-9B control with reasoning switched off uses the same weights.

Source: Hugging Face model API (https://huggingface.co/api/models/<weights>), fields cardData.license and safetensors.total, read on 10 November 2026. The weights page for each OpenRouter model is the hugging_face_id OpenRouter lists; Command R7B has none there, so its Cohere page was used. The five reasoning models were read the same way on 11 November 2026. Their active parameters, the share of the weights used for each token in a mixture-of-experts model, come from each weights page's model card (Gemma 4 26B A4B 3.8 billion, gpt-oss-20b 3.6 billion, Nemotron 3 Nano 3.5 billion); null means a dense model, which uses all its weights for every token.
