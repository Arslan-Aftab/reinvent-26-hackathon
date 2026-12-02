# Crack Me Up

An AI comedian that watches your face through the webcam and works out what makes you laugh, like Akinator for your sense of humour.

It starts with easy jokes. After each one it reads your reaction from the webcam, scores it 0–10, updates its guess about your humour ("I sense... a pun person who hates dad jokes") and picks a new style or escalates the one that landed. It reads each joke aloud, with animated text, emoji and a real sound effect (rimshot, sad trombone, boing). Between jokes a speech bubble adds a backhanded quip. Some bits are memes (the model picks an [Imgflip](https://imgflip.com/memetemplates) template and writes the captions) or TikTok and internet-culture bits. The webcam sits in a round spotlight, and the ring around it is the laugh meter.

## How it works

```mermaid
sequenceDiagram
  Browser->>Browser: MediaPipe crack meter tracks smile, hiding and laugh, and records the sensor peak
  Browser->>Browser: show joke, quip or meme, speak it, and play sound
  Browser->>Browser: capture 3 webcam frames during the reaction
  Browser->>server.py: POST /turn with frames, history, and sensor peak
  server.py->>Bedrock: Converse with Claude Haiku 5.5, images, history, and a forced tool call
  Bedrock-->>server.py: deliver reaction, score, quip, theory, style, joke, emoji, sound, meme, captions
  server.py-->>Browser: JSON and Imgflip template URL
```

- **Amazon Bedrock Converse API** with **Claude Haiku 5.5** (`eu.anthropic.claude-haiku-5-5`). One multimodal call per turn reads the face, updates the humour theory and writes the next joke.
- **Forced tool use** (`toolChoice`) gives structured JSON every turn, with no fragile parsing.
- The server is stateless. The browser sends the joke history each turn, so the model's "strategy" is the history plus its scores.
- **Memes:** at startup the server loads Imgflip's public template list (no key). The tool schema limits the model to those names, so it can only pick a real template.
- Browser-native features do the rest: `getUserMedia` for the webcam, `speechSynthesis` for the voice, Web Audio for the sound effects. No front-end dependencies.

The reusable pattern: a **closed feedback loop on a multimodal model**. Act, observe the human's reaction with the camera, score it and adapt. The same loop fits tutoring (is the learner confused?), UX testing or accessibility.

## Run it

Needs [uv](https://docs.astral.sh/uv/), AWS credentials with Bedrock access, Chrome and internet access (the server fetches the Imgflip template list at startup).

```sh
AWS_PROFILE=<your-profile> AWS_REGION=eu-west-2 uv run server.py
```

Open http://localhost:8000, allow the camera and press **Start the show**. Set `MODEL_ID` to use another Bedrock model.

## What's next

Generate images (Amazon Nova Canvas) for custom visual gags, and use Amazon Polly for a better comic voice.

## Credits

Sound effects are from Wikimedia Commons under CC BY, CC BY-SA and public domain licences. See [sounds/CREDITS.md](sounds/CREDITS.md). Meme templates come from [Imgflip](https://imgflip.com).
