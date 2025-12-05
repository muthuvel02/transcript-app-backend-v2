import groq

client = groq.Groq(api_key="YOUR_GROQ_KEY")

def summarize_text(text):
    prompt = f"Summarize this in 5–7 lines:\n\n{text}"

    response = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message["content"]
