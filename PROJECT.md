# Crack Me Up

**An AI comedian that watches your face and learns what makes you laugh, like Akinator for your sense of humour.**

## Why I built it

Everyone is too serious these days. We need more reasons to smile, to be ourselves and to not be afraid to show it. So I built a comedian that asks for nothing except a laugh.

## What it does

You press **Start the show** and try to keep a straight face. The AI tells a joke, reads it aloud and watches your face through the webcam. It scores your reaction from 0 to 10, guesses your humour ("I sense... a pun person who hates dad jokes") and picks the next joke to match. Each round it gets better at making you laugh.

## How I built it

- **Amazon Bedrock Converse API** with **Claude Haiku 5.5**. One multimodal call per turn reads three webcam frames, updates the humour theory and writes the next joke.
- **Forced tool use** returns structured JSON every turn: reaction, score, theory, style, joke, emoji, sound. No fragile parsing.
- **Stateless server.** The browser sends the joke history each turn. That history plus the scores is the model's "strategy".
- **Browser-native.** `getUserMedia` for the camera, `speechSynthesis` for the voice, Web Audio for the rimshot.
- **Tiny.** One Python file and one HTML file.

```mermaid
sequenceDiagram
  Browser->>Browser: show joke, speak it, play sound
  Browser->>Browser: capture 3 webcam frames during the reaction
  Browser->>server.py: POST /turn {frames, history}
  server.py->>Bedrock: Converse (Claude Haiku 5.5, images + history, forced tool call)
  Bedrock-->>server.py: deliver{reaction, score, theory, style, joke, emoji, sound}
  server.py-->>Browser: JSON
```

## The reusable pattern

A **closed feedback loop on a multimodal model**: act, watch the human react, score it, adapt. Swap the jokes and it fits tutoring (is the learner confused?), UX testing (where do users frown?) and accessibility (adapt to what a person can't say out loud).

## What I learned

This was my first time using a vision model, and my first hackathon. I usually move slowly because I obsess over my work. Shipping something that worked in 30 minutes was the lesson. Done and working beats perfect and late.

## What's next

- **Apple Watch connector** reading heart-rate variability (HRV), to catch people with a great poker face who are secretly cracking up inside.
- **GIFs and generated images** with Amazon Nova Canvas.
- **Amazon Polly** for a better comic voice.

## Screenshots

![Screenshot 1](screenshots/1-joke.png)
*A joke on screen while the camera watches.*

![Screenshot 2](screenshots/2-meter.png)
*The spotlight ring around your face fills with each laugh, under the AI's humour theory.*

![Screenshot 3](screenshots/3-log.png)
*The set list, showing the style change as it learns.*

## Try it

Repo: https://github.com/Arslan-Aftab/reinvent-26-hackathon

Needs [uv](https://docs.astral.sh/uv/), AWS credentials with Bedrock access, and Chrome.

```sh
AWS_PROFILE=<your-profile> AWS_REGION=eu-west-2 uv run server.py
```

Open http://localhost:8000 and allow the camera.
