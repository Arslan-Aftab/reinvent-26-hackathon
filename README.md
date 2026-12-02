# Crack Me Up

An AI comedian that watches your face through the webcam and works out what makes you laugh, like Akinator for your sense of humour.

It starts with easy jokes. After each one it reads your reaction from the webcam, scores it 0–10, updates its guess about your humour ("I sense... a pun person who hates dad jokes") and picks a new style or escalates the one that landed. It reads each joke aloud, with animated text, emoji and a real sound effect (rimshot, sad trombone, boing). Between jokes a speech bubble adds a backhanded quip. Some bits are memes (the model picks an [Imgflip](https://imgflip.com/memetemplates) template and writes the captions) or TikTok and internet-culture bits. The webcam sits in a round spotlight, and the ring around it is the laugh meter.

## The game in short

**Models**
- Claude Haiku 5.5 on Amazon Bedrock is the comedian.
- Google MediaPipe Face Landmarker is the eyes. It runs in the browser.

**How it works**
- You keep a straight face. It learns your resting face.
- You give your biggest smile. It rates it out of 10.
- Your biggest smile becomes 100% on the meter.
- The crack line sits at 70%.
- Then the jokes start.

**The laugh detector**
- MediaPipe reads 52 face muscles about 30 times a second.
- It compares each frame to your resting face.
- It tracks three states.
- Smiling: mouth corners and cheeks go up.
- Hiding a smile: pressed lips, a lopsided smirk, dimples.
- Laughing: mouth open while smiling, eyes crinkle.
- The ring shows the strongest state. It turns green, then yellow, then red.

**The rules**
- Smile or laugh past the line for 0.6 seconds and you lose.
- Hiding a smile stops just under the line. Holding it in is allowed.
- One twitch or blink does nothing.

**The laugh engine**
- After each joke, the browser sends 3 photos and the peak sensor reading to Claude.
- Claude scores your reaction out of 10 and names your emotion.
- It guesses your sense of humour, Akinator-style.
- A flop means a new style. A hit or a hidden smile means it pushes harder.
- Styles include puns, roasts of what it sees, absurd bits, TikTok trends and memes.
- Between jokes it pops up a cheeky quip.
- It picks a sound: rimshot, sad trombone, boing, fanfare or laugh track.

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
