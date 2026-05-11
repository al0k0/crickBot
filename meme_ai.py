from dotenv import load_dotenv
from groq import Groq
import random
import os


load_dotenv()

client = Groq(
    api_key = os.getenv("GROQ_API_KEY")
   

)

fallback_memes = [
    "Pressure cooker full seeti mode 💀",
    "Bowler ka confidence hawa me 🚀",
    "Fielders bas audience bane hue hain 😭",
    "Ye batting nahi action sequence hai 👀"
]

def make_meme(
   ball,
    commentary,
    score="",
    need="",
    special="",
    over=""
):
    prompt = f"""
You are a funny cricket expert and meme commentator.

Analyze the FULL cricket situation carefully before joking.

Current Ball:
{ball}

Commentary:
{commentary}

Score:
{score}

Match Situation:
{need}

Over:
{over}

Special Event:
{special}

Rules:
- Understand cricket deeply before joking
- If batter already scored well, respect performance
- Roast only if dismissal was stupid/choke/funny
- If catch was brilliant, praise fielder
- If bowler dominated, praise bowler
- If pressure high, mention tension
- If six/four incredible, hype batter
- If collapse happening, mention panic
- If dropped catch, joke on fielding
- If run-out confusion, joke accordingly
- Make meme contextual and intelligent
- Joke must match EXACT situation
- Respect good innings
- React like a Gen-Z cricket fan
- Use modern meme language
- Add fitting emojis naturally
- Emojis should match mood dynamically
- Hinglish
- Gen-Z style
- Max 15 words
- One line only
- No hashtags
"""

    try:

        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return res.choices[0].message.content.strip()

    except:
        return random.choice(fallback_memes)