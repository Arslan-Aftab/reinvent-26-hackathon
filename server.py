# /// script
# requires-python = ">=3.12"
# dependencies = ["boto3"]
# ///
"""Crack Me Up: a comedian that watches your face and learns what makes you laugh."""
import base64
import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

import boto3

MODEL_ID = os.environ.get("MODEL_ID", "eu.anthropic.claude-haiku-5-5")
bedrock = boto3.client("bedrock-runtime")

SYSTEM = """You are an Akinator-style stand-up comedian. Your one goal: make the person on camera smile, then laugh.
Each turn you get webcam frames captured WHILE they reacted to your last bit, plus the history of bits and scores.
1. Read their face honestly: score the reaction 0 (stone face) to 10 (crying laughing).
2. Update your theory of their sense of humour. Start broad and easy (puns, dad jokes, absurdism, observational,
   dark-ish but kind, wordplay, nerdy/tech, physical/silly, roast of their visible surroundings or outfit).
   Probe a new style when one flops; double down and escalate when one lands. Use what you SEE (glasses, hat,
   background, expression) for personal, observational bits. Keep it kind and PG-13.
3. Deliver the next bit: short (max 2 sentences), punchy, built for spoken delivery.
Always call the `deliver` tool."""

TOOL = {
    "toolSpec": {
        "name": "deliver",
        "description": "Score the last reaction and deliver the next bit.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "reaction": {"type": "string", "description": "What you saw on their face, 1 short sentence."},
                "score": {"type": "integer", "minimum": 0, "maximum": 10},
                "quip": {"type": "string", "description": "Shown on screen, not spoken, between jokes: a cheeky backhanded "
                         "aside to the audience or a self-aware note on how your last bit went, max 12 words. E.g. "
                         "'Tough crowd. Noted: puns are dead to you.' Empty string on the first turn."},
                "theory": {"type": "string", "description": "Akinator-style guess, e.g. 'I sense... a pun person who hates dad jokes.'"},
                "style": {"type": "string", "description": "Humour style of the next bit, 1-3 words."},
                "joke": {"type": "string"},
                "emoji": {"type": "string", "description": "1-3 emoji that illustrate the joke."},
                "sound": {"type": "string", "enum": ["rimshot", "boing", "trombone", "tada", "none"]},
            },
            "required": ["reaction", "score", "quip", "theory", "style", "joke", "emoji", "sound"],
        }},
    }
}


def next_turn(frames: list[str], history: list[dict]) -> dict:
    log = "\n".join(f"- [{h['style']}] \"{h['joke']}\" -> score {h['score']}/10 ({h['reaction']})" for h in history)
    text = f"History so far:\n{log}" if history else "First turn. Frame shows them before any joke. Open easy."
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
    return next(b["toolUse"]["input"] for b in resp["output"]["message"]["content"] if "toolUse" in b)


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            out, code = next_turn(body.get("frames", []), body.get("history", [])), 200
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
