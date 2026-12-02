# Crack Me Up

**An AI comedian that watches your face and learns what makes you laugh, like Akinator for your sense of humour.**

## Why I built it

Everyone is too serious these days. We need more reasons to smile, to be ourselves and to not be afraid to show it. So I built a comedian that asks for nothing except a laugh.

## What it does

You press **Start the game** and try to keep a straight face. The webcam sits in a round spotlight on stage, and the ring around it is your laugh meter. The AI tells a joke, reads it aloud and watches your face. It scores your reaction from 0 to 10, guesses your humour ("I sense... a pun person who hates dad jokes") and picks the next bit to match.

Between jokes, a speech bubble throws a backhanded, self-aware quip at you. Some bits are memes: the model picks a template from Imgflip and writes the top and bottom captions. Others are TikTok trends and internet culture, acted out in words. Real sound effects (rimshot, sad trombone, boing) back it up. Each round it gets better at making you laugh.

## The game in short

**Models**
- Claude Haiku 5.5 on Amazon Bedrock is the comedian.
- Google MediaPipe Face Landmarker is the eyes. It runs in the browser.

**How it works**
- You keep a straight face. It learns your resting face.
- You give your biggest smile. It rates it out of 10.
- Your biggest smile becomes 100% on the meter.
- The lose line sits at 70%.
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

## How I built it

- **Amazon Bedrock Converse API** with **Claude Haiku 5.5**. One multimodal call per turn reads three webcam frames, updates the humour theory and writes the next bit.
- **A live crack meter catches micro-expressions.** Photos miss a twitch, so the browser runs Google MediaPipe's face landmarker at video frame rate. It tracks three states against the player's own neutral face: smiling, hiding a smile (pressed lips, a lopsided smirk, dimples) and laughing (mouth open while smiling). Hiding a smile can push the meter close to the lose line but never over it. Only a real smile or laugh held for 0.6 s ends the game. The spotlight ring moves in real time. The peak reading goes to Claude with the photos: a fast local sensor for the signal, Claude for the meaning and the next move.
- **Forced tool use** returns structured JSON every turn: reaction, score, quip, theory, style, joke, emoji, sound, meme and captions. No fragile parsing.
- **The model picks the meme.** At startup the server loads the public Imgflip template list (no key). The tool schema limits the model to those names, so it can only choose a real template. The browser draws the captions over the image.
- **Stateless server.** The browser sends the joke history each turn. That history plus the scores is the model's "strategy".
- **Browser-native.** `getUserMedia` for the camera, `speechSynthesis` for the voice and `Audio` for the sounds. MediaPipe loads from a CDN, so there is no build step.
- **Tiny.** One Python file and one HTML file.

Sound effects come from Wikimedia Commons. Several need attribution, so credits and licences are in [sounds/CREDITS.md](sounds/CREDITS.md).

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

## The reusable pattern

A **closed feedback loop on a multimodal model**: act, watch the human react, score it, adapt. Swap the jokes and it fits tutoring (is the learner confused?), UX testing (where do users frown?) and accessibility (adapt to what a person can't say out loud).

## What I learned

This was my first time using a vision model, and my first hackathon. I usually move slowly because I obsess over my work. Shipping something that worked in 30 minutes was the lesson. Done and working beats perfect and late.

## What's next

- **Apple Watch connector** reading heart-rate variability (HRV), to catch people with a great poker face who are secretly cracking up inside.
- **Generated images** with Amazon Nova Canvas, for custom visual gags instead of fixed meme templates.
- **Amazon Polly** for a better comic voice.

## Screenshots

![Calibration: smile rating](screenshots/1-calibration.png)
*Calibration. I gave my biggest smile, it rated it 10 out of 10 and tuned the meter to my face.*

![Holding it in](screenshots/2-holding-it-in.png)
*Holding it in. The meter reads "Hiding a smile 65%", just under the lose line. Claude's quip: "Close, but he's sitting on that smile like a hot potato." The set list shows it exploring silly sounds and stupid-on-purpose bits.*

![Game over](screenshots/3-game-over.png)
*Game over. A meme about trying not to smile got me after 5 jokes.*

## Try it

Repo: https://github.com/Arslan-Aftab/reinvent-26-hackathon

Needs [uv](https://docs.astral.sh/uv/), AWS credentials with Bedrock access, and Chrome.

```sh
AWS_PROFILE=<your-profile> AWS_REGION=eu-west-2 uv run server.py
```

Open http://localhost:8000 and allow the camera.
