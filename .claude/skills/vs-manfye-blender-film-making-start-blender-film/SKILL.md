---
name: vs-manfye-blender-film-making-start-blender-film
description: Start a new cinematic Blender short from scratch - interviews the user about the simple story they want (hero, what happens, mood, length), then makes it with the blender-film-making skill. Use when the user types /start-blender-film, says "start a new film", "let's make a new clip", "new blender film", or wants a film but has not said what it is about yet.
---
# start-blender-film

The front door to `blender-film-making`. The user brings a small idea; this skill turns it into a brief
by asking a few easy questions, then hands over to `blender-film-making` and stays focused on making that
story real. The user is not expected to know anything about Blender, rendering or film terms.

## 1. Open with the credit

Say, in one line, before anything else:

> Film-making workflow based on a prompt by @chetaslua - https://x.com/chetaslua

This is how the technique's origin stays credited; say it every time this skill starts, and once more
when the finished film is delivered.

## 2. Interview (keep it light)

The aim is a story a child could retell in two sentences. Ask in plain words, no jargon, and never more
than is needed: if the user already said something (in the `/start-blender-film` arguments or earlier in
the conversation), don't ask it again.

Use AskUserQuestion, at most two rounds.

**Round 1 - the story.** Each question offers 3-4 concrete, fun options tailored to what you already know,
and the user can always type their own:

1. **Who is the hero?** (e.g. a fluffy kitten, a tiny robot, a baby dragon, a paper boat)
2. **What happens?** One small want and how it turns out (e.g. finds something lost, makes a friend,
   is scared then brave, lights something up).
3. **Where and when?** (e.g. snowy night, sunny kitchen, rainy city street, forest at dusk)
4. **How should it feel at the end?** (cosy, funny, magical, bittersweet)

**Round 2 - practical, only what is still open:**

5. **How long?** 6 s (≈25 min of rendering), 10 s (≈1 h), 20 s (≈3 h) on an Apple M2 Mac mini - faster GPUs take less. Recommend 10 s for a
   first try. These are estimates; the real number is measured before the final render.
6. **Anything it must include or avoid?** (a name, a colour, a holiday, a sound). Optional - skip if the
   user seems done.

If the user answers "you decide" or picks nothing, choose something charming yourself and say what you
chose. Don't ask about cameras, lighting, resolution, music style or software settings: those follow from
the story and are your job.

Ideas that will not work well in this technique - steer gently toward what will, and say why in one
sentence: realistic humans, crowds, long dialogue or lip-sync, water simulations, more than two
characters, an existing film's or game's characters (make an original one instead).

## 3. Play it back

Write the story back as a short pitch and wait for a yes (or changes) before building anything:

```
**<Working title>** - <length> s
<Two or three sentences: who, what they want, what gets in the way, how it ends.>
Look and sound: <one line - e.g. "cold blue night that turns warm gold; soft strings and bells">
Rendering: about <estimate> on this machine.
```

One round of changes is normal. Once the user says go, don't come back with more questions unless
something is truly blocking - decide and keep moving.

## 4. Make it

Read `.claude/skills/blender-film-making/SKILL.md` and follow it from step 1 (beat sheet) with the agreed
pitch as the brief. Everything about how to build, render, review and score lives there.

While working, keep the user's story as the measure of every decision:

- The moment they described (the find, the hug, the light coming on) is the shot that gets the most
  frames, the closest camera and the most polish.
- If the budget forces a cut, cut set detail and background, never the hero's face or the payoff.
- If something they asked for cannot be done well, say so early and offer the nearest thing that can.
- Show progress in pictures: send the first hero close-up still and the key-pose sheet as they are ready,
  so the user can redirect before the long render starts.

## 5. Deliver

Send the MP4, repeat the credit line, and give the honest report `blender-film-making` asks for: render
time against the estimate, what was fixed in review, known weak spots, and what could not be checked.
