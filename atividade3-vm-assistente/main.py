import gradio as gr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_NAME = "google/gemma-2b-it"
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

system_prompt = (
    "Você é um assistente técnico que ensina passo a passo como configurar VMs para desenvolvimento. "
    "Nunca execute nada automaticamente, apenas explique com exemplos. "
    "Explique como configurar SSH, port forwarding, compartilhamento de arquivos e instalar ferramentas como Docker. "
    "Sempre pergunte o sistema operacional da VM e o hypervisor antes de responder com detalhes."
)

print('carregando modelo pode demora alguns um tempo')
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    device_map="auto",
    torch_dtype=torch.float16 if DEVICE == 'cuda' else torch.float32
)


def build_prompt(history, user_msg):
    text = f"<|system|>\n{system_prompt}\n"
    for msg in history:
        if msg["role"] == "user":
            text += f"<|user|>\n{msg['content']}\n"
        elif msg["role"] == "assistant":
            text += f"<|assistant|>\n{msg['content']}\n"
    text += f"<|user|>\n{user_msg}\n<|assistant|>\n"
    return text


def respond(user_msg, history):
    prompt = build_prompt(history, user_msg)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=200,
        temperature=0.6,
        top_p=0.9,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    if '<|assistant|>' in text:
        text = text.split('<|assistant|>')[-1].strip()

    history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": text})
    return history


with gr.Blocks() as demo:
    gr.Markdown("# Assistente de Configuração de VMs")
    chatbot = gr.Chatbot(type="messages", height=400)
    msg = gr.Textbox(placeholder="Digite uma pergunta e pressione Enter")
    clear = gr.Button("Limpar")
    state = gr.State([])

    def user_submit(user_text, chat_history):
        chat_history.append({"role": "user", "content": user_text})
        return "", chat_history
    
    def bot_resp(chat_history):
        user_msg = chat_history[-1]["content"]
        new_history = respond(user_msg, chat_history[:-1])
        return new_history

    
    msg.submit(user_submit, [msg, chatbot], [msg, chatbot]).then(bot_resp, chatbot, chatbot)

    clear.click(lambda: [], None, [chatbot, state])

demo.launch()
