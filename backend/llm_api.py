import openai

def call_llm(prompt, model="gpt-4o", api_key=None, max_tokens=512):
    client = openai.OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens
    )
    return response.choices[0].message.content

def extract_template_from_html(html_content, prompt_template_path, api_key):
    with open(prompt_template_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()
    prompt = prompt_template.format(html=html_content)
    return call_llm(prompt, api_key=api_key)