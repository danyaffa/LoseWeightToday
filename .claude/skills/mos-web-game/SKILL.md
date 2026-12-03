---
name: mos-web-game
description: Turn a game idea into a small, playable browser game: a short brief agreed first, a first build in its own folder, automated play checks in a real browser, then one change at a time with a checkpoint before each. Nothing is written before the brief is approved.
argument-hint: "[game idea] [brief | build | improve]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Web Game

Read .claude/mos/policy/core-policy.md first and follow it.

Goal: a game a person can open in a browser and actually play, on a laptop and a phone, that matches what the developer pictured. Small and finished beats large and half-built. A first version should be playable within one session.

Three modes. Ask which one if the developer did not say:
- **brief**: questions and a one-page brief only. Nothing is built. This is the default for a new idea.
- **build**: make the first playable version from an approved brief.
- **improve**: change an existing game one feature or fix at a time.

## 1. Ask a few questions (read-only)
Ask at most six short questions, in plain words, and offer a sensible default for each so the developer can just say "yes":
1. What kind of game is it (for example a platformer, puzzle, endless runner, card game, quiz, top-down shooter, idle clicker)?
2. What does the player do every few seconds, and how do they win or lose?
3. Which devices matter: keyboard, mouse, touch, or a game controller?
4. What should it look and feel like: calm or fast, cute or serious, pixel art, flat shapes or hand-drawn?
5. How long is one round, and is there a score, levels or a save?
6. Is it a stand-alone game or part of an existing website or app?

If the project already has a game, read its files first and say what you found (engine, folder layout, how it starts) before asking anything.

## 2. Write the brief and wait for approval
Write a one-page brief the developer can read in a minute:
- one sentence that describes the game;
- the core loop: what the player sees, does and gets back, in three or four lines;
- controls for each device chosen in step 1;
- win, lose and scoring rules;
- the look: a few colours, shapes or art style, and sound on or off by default;
- what is **not** in the first version (multiplayer, accounts, shops, level editors and so on);
- the technical choice (step 3) in one line.

Stop and ask for approval. Change the brief until the developer agrees. Never start building before that.

## 3. Choose the simplest tools that fit
- Prefer plain HTML, CSS and JavaScript with a single `<canvas>` for small 2D games. It needs no build step and runs anywhere.
- Use a game library only when the brief needs what it gives (physics, tile maps, many sprites, scenes). If the project already uses one, keep it. Adding any new library, engine or package needs the developer's approval, with the reason in one line.
- Inside an existing React, Vue or Next.js app, put the game in its own component and folder and keep the game loop out of the framework's re-render cycle.
- Use only art and sound the developer supplies or approves, or simple shapes drawn in code. Never copy characters, names, levels, art or music from existing games. Credit anything that needs credit.

## 4. Build the first version (only after approval)
1. Show the list of files and the folder you plan to create, for example `games/<game-name>/`, and wait for approval.
2. Structure the code so it is easy to change later:
   - one clear game loop using `requestAnimationFrame`, with movement scaled by elapsed time so speed is the same on fast and slow screens;
   - separate parts for input, game state, update rules and drawing;
   - all tuning numbers (speed, gravity, spawn rate, lives, timer) in one settings object near the top, with a comment on each.
3. Handle input for every device in the brief: keyboard and mouse, touch with on-screen buttons large enough for a thumb, and a controller only if asked.
4. Add a start screen, a pause (also when the browser tab is hidden), a game-over screen with the score, and a restart that fully resets state.
5. Make it fit the screen: the canvas scales to the window without stretching, stays sharp on high-density screens, and works in portrait and landscape where the brief allows.
6. Save only what the brief asks for (best score, settings) in the browser's local storage, and cope when storage is unavailable.
7. Respect players: sound starts only after the first click or tap and has a mute button; respect `prefers-reduced-motion` by reducing shake and flashing; avoid fast full-screen flashes.

## 5. Check it really plays
Use the `visual-check`, `e2e-generator` or `cross-platform-test` services where they are set up. Otherwise run the project's existing browser test tool if it has one. If none is available, say so and check by reading the code, marking the result "not played in a browser".

Check, and report each as passed, failed or not checked:
- the page loads with no errors in the browser console;
- the start screen appears and the game starts with each control in the brief;
- simulated key presses or taps move the player as expected;
- a round can be lost and restarted, and the score resets;
- nothing overflows or overlaps at 375, 768 and 1280 px wide;
- the frame rate stays smooth (roughly 60 frames a second) on an ordinary laptop for one minute of play;
- every rule in the brief exists in the code.

Automated checks cannot tell whether the game is fun. Always say that a person still needs to play it, and ask the developer to try a round and say what felt wrong.

## 6. Improve one change at a time
1. Agree on one change: a feature, a fix or a feel adjustment ("jumps feel floaty").
2. Create a checkpoint first, with the `checkpoint` service or a git commit, so the change can be undone.
3. For feel changes, adjust the settings object and say which numbers changed and from what to what. Offer an optional on-screen tuning panel for development only, hidden in the released build.
4. Run the checks from step 5 again after every change.
5. When the list grows long, help the developer cut it down: what must ship, what can wait, and a simple polish list (sound, small animations, a clear first-play hint).

## 7. Putting it online
Publishing the game follows the normal MOS release steps through `verify-deploy` or `release-manager`, and every deploy, push or upload to a game store needs the developer's approval first. For a game inside a phone app store, hand over to `native-app` and `app-store-ready`. Before any public release, run `legal-pages` if the game collects any data and `speed` for loading time.

End with the communication footer: the end-of-task report and the Mission Control block from the core policy, and append a ledger entry when files changed.
