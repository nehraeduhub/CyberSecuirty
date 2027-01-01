import os
from sarvamai import SarvamAI

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])
resp = client.chat.completions(
    model="sarvam-105b",
    messages=[{"role": "user", "content": "Namaste! Ek line mein batao, cyber fraud se kaise bachein?"}],
)
print(resp.choices[0].message.content)
