---
name: mos-watch-video
description: Watch a video from a YouTube, Facebook, Instagram or TikTok link, or from a local file: transcript with timestamps, sampled key frames, then a timestamped summary of what was said and shown.
argument-hint: "[video URL or file path] [question]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Watch Video

Read .claude/mos/policy/core-policy.md first and follow it.

Goal: actually hear and see the video, then answer the developer's question about it. Never claim to have watched a video when only its title or description was read.

## 1. Check tools and access (read-only)

1. Check that `yt-dlp`, `ffmpeg` and `ffprobe` are on the PATH. If any is missing, say which one, and get the developer's approval before adding it. Never add software silently.
2. Work in a scratch folder outside the project, for example `$TMPDIR/mos-video/<date>/`. Never write video files into the repository.
3. Read the metadata only: `yt-dlp --skip-download --print "%(title)s | %(duration_string)s | %(uploader)s" "<URL>"`.
4. If the host refuses the connection (for example a 403 from a proxy) or asks for a login, stop retrying. Do not switch to other download tools, mirrors or caches. Go to step 6.

## 2. Transcript first (cheapest, usually enough)

1. Captions: `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*,en" --sub-format vtt -o "v.%(ext)s" "<URL>"`.
2. Turn the VTT into `transcript.txt` with one `[hh:mm:ss] text` line per caption. Drop timing lines, markup tags and repeated lines (auto-captions repeat each line).
3. No captions: extract the audio (`yt-dlp -f "ba/b" -x --audio-format mp3 -o "audio.%(ext)s" "<URL>"`) and transcribe it with a local speech-to-text tool already present (for example faster-whisper, `base` model; `tiny` for videos over 30 minutes). If none is present, ask for approval before adding one. Label the output "machine transcript".

## 3. Key frames (when visuals matter)

Use this for demos, app or website walkthroughs, code on screen, slides, and reels with text overlays.

1. Download at most 480p: `yt-dlp -f "bv*[height<=480]+ba/b[height<=480]/b" -o "video.%(ext)s" "<URL>"`.
2. Read the duration with `ffprobe`. Sample about 12 evenly spaced frames at 640 px wide (`fps=12/<duration>`). For clips under 90 seconds use `fps=1`. Also save scene changes (`select='gt(scene,0.4)'`).
3. Look at no more than 15 frames, spread across the timeline. Note each frame's timestamp.
4. Read on-screen text exactly: commands, URLs, settings, prices, tool names.

## 4. Local files

For a file the developer supplies, skip `yt-dlp` and run steps 2.3 and 3.2 to 3.4 on that file.

## 5. Answer

1. Lead with the answer to the developer's question.
2. Give a summary with timestamps, for example `[02:14] shows how to connect the webhook`.
3. List the exact steps, commands and settings spoken or shown, each with its timestamp. Mark anything partly unreadable as UNCLEAR.
4. If the video teaches a workflow the developer wants to reuse, propose it as a plan task or a new MOS skill. Implement nothing without approval.
5. State what was watched, for example: `Watched: auto-captions + 12 frames + 4 scene changes`. Report each part as DONE, BLOCKED or NOT RUN.

## 6. When the host is blocked or needs a login

In this order:
1. Run the same steps on the developer's own computer (Claude Code locally, or a connected device shell). Its network is usually not sandboxed.
2. For a private Facebook or Instagram reel, ask the developer to export it, screen-record it, or download it while signed in, then use step 4. Never ask for or store passwords or cookies.
3. As a last resort, read the page title and description with WebFetch, and say plainly that this is metadata, not the video.

Do not reproduce long transcripts of copyrighted videos. Summarise, and quote only short passages.

Delete the scratch folder after the answer, unless the developer asks to keep the files.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
