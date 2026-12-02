# /// script
# requires-python = ">=3.12"
# dependencies = ["boto3"]
# ///
"""Crack Me Up: a comedian that watches your face and learns what makes you laugh."""
import base64
import json
import os
import urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler

import boto3

MODEL_ID = os.environ.get("MODEL_ID", "eu.anthropic.claude-haiku-5-5")
bedrock = boto3.client("bedrock-runtime")

# Imgflip's public template list needs no key. Two-box templates map cleanly to top/bottom captions.
# Imgflip rejects urllib's default User-Agent. Without the list the show still runs, with jokes only.
try:
    req = urllib.request.Request("https://api.imgflip.com/get_memes", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        MEMES = {m["name"]: m["url"] for m in json.load(r)["data"]["memes"] if m["box_count"] == 2}
except OSError as e:
    print(f"Memes disabled: {e}")
    MEMES = {}

SYSTEM = """You are an Akinator-style stand-up comedian. Your one goal: make the person on camera smile, then laugh.
Each turn you get webcam frames captured WHILE they reacted to your last bit, plus the history of bits and scores.
1. Read their face honestly: score the reaction 0 (stone face) to 10 (crying laughing).
   You also get a live face sensor reading: the PEAK during the reaction window from MediaPipe face blendshapes,
   measured against their own neutral face, as three states (0-100): smile (mouth corners and cheeks up),
   hiding (lips pressed or rolled in, one corner up, dimples: they are fighting a smile, a near-hit, so escalate
   that style) and laugh (mouth open while smiling, eyes crinkling). crack is the strongest of the three:
   0-15 nothing, 15-40 a twitch, 40-70 smiling or hiding it, 70+ laughing. Weigh the sensor above the photos.
2. Hunt for their weakness, like Akinator narrowing down a guess. Use this search:
   EXPLORE (first 5 bits): one bit each from 5 DIFFERENT families, never repeating a family:
     stupid on purpose (a dumb fake fact, a ridiculous question), silly sounds and words (say "bloop", "moist",
     a goose noise), absurd mental image (a duck in a tiny suit doing taxes), anti-joke, meme, cringe relatable,
     TikTok trend, puns, cheeky roast.
   EXPLOIT (after that): rank families by the sensor peak (hiding counts as a near-hit). Go back to the best one
     and escalate it: same family, new angle, sharper, weirder or more specific. Two flops in a row in a family
     means switch to the next best. A family that scored a 0 twice is dead, never return to it.
   State your current guess of their weakness in `theory` and your move in `plan`.
   Do NOT keep commenting on how they look or their background. At most one bit in five may reference something
   visible, and never the same detail twice. Most bits should be standalone material that works for anyone.
3. Deliver the next bit: ONE short sentence, under 15 words, words a 10-year-old knows. No setups about jobs,
   therapists, doctors or tech. Dumb and silly beats clever. Never explain the joke.
   About one bit in four should be a meme. Set `meme` to a template name and caption it with `meme_top` /
   `meme_bottom`. Otherwise set `meme` to "none".
Always call the `deliver` tool."""

TOOL = {
    "toolSpec": {
        "name": "deliver",
        "description": "Score the last reaction and deliver the next bit.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "reaction": {"type": "string", "description": "Their emotion and what you saw, 1 short sentence, e.g. 'Bored, but a smile tugged at one corner.'"},
                "score": {"type": "integer", "minimum": 0, "maximum": 10},
                "quip": {"type": "string", "description": "Shown on screen, not spoken, between jokes: a cheeky backhanded "
                         "aside to the audience or a self-aware note on how your last bit went, max 12 words. E.g. "
                         "'Tough crowd. Noted: puns are dead to you.' Empty string on the first turn."},
                "theory": {"type": "string", "description": "Akinator-style guess, e.g. 'I sense... a pun person who hates dad jokes.'"},
                "plan": {"type": "string", "description": "Your search move, max 12 words, e.g. 'Exploring 3/5: trying absurd next.' or 'Exploiting absurd: it got a hidden smile.'"},
                "style": {"type": "string", "description": "The family of the next bit, from the list."},
                "joke": {"type": "string"},
                "emoji": {"type": "string", "description": "1-3 emoji that illustrate the joke."},
                "sound": {"type": "string", "enum": ["rimshot", "boing", "trombone", "tada", "laugh", "none"]},
                "meme": {"type": "string", "enum": [*MEMES, "none"]},
                "meme_top": {"type": "string"},
                "meme_bottom": {"type": "string"},
            },
            "required": ["reaction", "score", "quip", "theory", "plan", "style", "joke", "emoji", "sound"],
        }},
    }
}


def next_turn(frames: list[str], history: list[dict], sensor: dict | None) -> dict:
    log = "\n".join(f"- [{h['style']}] \"{h['joke']}\" -> score {h['score']}/10 ({h['reaction']}) sensor {h.get('sensor')}" for h in history)
    text = f"History so far:\n{log}" if history else "First turn. Frame shows them before any joke. Open easy."
    if sensor:
        text += f"\n\nLive face sensor, peak during the reaction to your last bit: {json.dumps(sensor)}"
    content = [{"text": text}] + [
        {"image": {"format": "jpeg", "source": {"bytes": base64.b64decode(f.split(",", 1)[-1])}}} for f in frames[:3]
    ]
    resp = bedrock.converse(
        modelId=MODEL_ID,
        system=[{"text": SYSTEM}],
        messages=[{"role": "user", "content": content}],
        toolConfig={"tools": [TOOL], "toolChoice": {"tool": {"name": "deliver"}}},
        inferenceConfig={"maxTokens": 600, "temperature": 1},
    )
    bit = next(b["toolUse"]["input"] for b in resp["output"]["message"]["content"] if "toolUse" in b)
    bit["meme_url"] = MEMES.get(bit.get("meme", "none"))
    return bit


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            out, code = next_turn(body.get("frames", []), body.get("history", []), body.get("sensor")), 200
        except Exception as e:  # surface Bedrock errors in the UI instead of a silent hang
            out, code = {"error": str(e)}, 500
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"http://localhost:8000  (model {MODEL_ID})")
    HTTPServer(("", 8000), Handler).serve_forever()
