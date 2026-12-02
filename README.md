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
- Browser-native features do the rest: `getUserMedia` for the webcam, `speechSynthesis` for the voice and `Audio` for the sound effects. MediaPipe loads from a CDN, so there is no build step.

The reusable pattern: a **closed feedback loop on a multimodal model**. Act, observe the human's reaction with the camera, score it and adapt. The same loop fits tutoring (is the learner confused?), UX testing or accessibility.

## Set up and run

You need a computer with a webcam, Google Chrome, an internet connection and an AWS account. Everything else is installed below.

> **Note**
> Use Chrome. Safari cannot play the `.ogg` sound effects. The page also loads MediaPipe, Google Fonts and the Imgflip meme list from the internet.

### 1. Install uv

[uv](https://docs.astral.sh/uv/) runs the server. It downloads the right Python version and the `boto3` dependency by itself, so you do not need Python installed.

macOS or Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a new terminal, then check it works:

```sh
uv --version
```

### 2. Give the server AWS credentials

Install the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), then sign in. With IAM Identity Center (SSO):

```sh
aws configure sso
```

Or with an access key:

```sh
aws configure
```

Check it works. Replace `<your-profile>` with the profile name you chose (use `default` if you skipped naming one):

```sh
aws sts get-caller-identity --profile <your-profile>
```

The identity needs permission for `bedrock:InvokeModel` on the Claude model.

### 3. Check you can call Claude on Bedrock

The app uses the `eu.anthropic.claude-haiku-5-5` inference profile in `eu-west-2`. Run one test call:

```sh
aws bedrock-runtime converse --profile <your-profile> --region eu-west-2 \
  --model-id eu.anthropic.claude-haiku-5-5 \
  --messages '[{"role":"user","content":[{"text":"Say hi"}]}]'
```

A JSON reply with `"text"` means it works. An `AccessDeniedException` means the account has not enabled Anthropic models yet: open the [Amazon Bedrock console](https://console.aws.amazon.com/bedrock/), go to **Model catalog**, pick Claude Haiku 5.5 and submit the first-use form.

> **Note**
> Outside Europe, use another inference profile: set `MODEL_ID=global.anthropic.claude-haiku-5-5` and your own `AWS_REGION` in step 5.

### 4. Get the code

```sh
git clone https://github.com/Arslan-Aftab/reinvent-26-hackathon.git
cd reinvent-26-hackathon
```

### 5. Start the server

```sh
AWS_PROFILE=<your-profile> AWS_REGION=eu-west-2 uv run server.py
```

It prints `http://localhost:8000 (model eu.anthropic.claude-haiku-5-5)` when ready. If it prints `Memes disabled`, the game still works, without memes.

### 6. Play

Open http://localhost:8000 in Chrome, allow the camera and turn the sound on. Press **Start the game** and follow the spoken instructions.

## What's next

Generate images (Amazon Nova Canvas) for custom visual gags, and use Amazon Polly for a better comic voice.

## Credits

Sound effects are from Wikimedia Commons under CC BY, CC BY-SA and public domain licences. See [sounds/CREDITS.md](sounds/CREDITS.md). Meme templates come from [Imgflip](https://imgflip.com).
