# Setting up your character

Image Reaction shows one picture while you are quiet and another while you talk. It can also swap in a blink picture every few seconds. This guide covers making the pictures, then setting them up in OBS. Install the plugin first, on [Mac](https://github.com/realworldbuilder/obs-image-reaction#quick-start-macos) or [Windows](https://github.com/realworldbuilder/obs-image-reaction#quick-start-windows).

## The pictures you need

| Status | Mouth | Eyes | OBS setting | Needed? |
| --- | --- | --- | --- | --- |
| Silent | closed | open | Image when silence | Yes |
| Speaking | open | open | Image when sound | Yes |
| Silent, blinking | closed | closed | Blink image when silence | Optional |
| Speaking, blinking | open | closed | Blink image when sound | Optional |

| Silent | Speaking | Silent, blinking | Speaking, blinking |
| :---: | :---: | :---: | :---: |
| <img src="silent.webp" width="180" alt="Mouth closed, eyes open"> | <img src="speaking.webp" width="180" alt="Mouth open, eyes open"> | <img src="silent-blink.webp" width="180" alt="Mouth closed, eyes closed"> | <img src="speaking-blink.webp" width="180" alt="Mouth open, eyes closed"> |

Two pictures are enough to start. A status without a blink picture doesn't blink.

## Making a matching set

The trick is to make **one** picture, then change only the mouth and eyes. If anything else differs, the character jumps every time the picture swaps.

1. **Start with the silent picture.** Mouth closed, eyes open.
2. **Copy it and open the mouth.** Save it as the speaking picture.
3. **Copy each of those and close the eyes.** Save them as the blink pictures.
4. **Check the match.** Flip between the files in an image viewer. Only the mouth and eyes should move.

For every file:

- **Keep the same width and height.** Don't crop or trim them separately. Pictures of different sizes line up at the top left corner, so the character shifts.
- **Use PNG with a transparent background** if you want your game or camera to show behind the character. WebP, JPG and animated GIF work too, but JPG has no transparency.
- **Around 1000 pixels tall is plenty** for most streams. You can resize the source in OBS.

**In a drawing app:** put the mouth and eyes on their own layers, then show or hide them and export the full canvas each time.

**With an AI image tool:** make the silent picture first, then give it that picture and ask for one edit at a time, such as "Same image, same framing. Only change: mouth open as if talking." Generating each picture from scratch rarely matches. If the tool shifts the character slightly, paste only the new mouth or eyes over the original in an image editor.

Keep all the files in one folder that won't move, for example:

```
my-character/
  silent.png
  speaking.png
  silent-blink.png
  speaking-blink.png
```

OBS remembers where each file is, so moving or renaming the folder makes the character disappear.

## Setting it up in OBS

1. In **Sources**, click **+** and add **Image Reaction**.
2. Choose the files for **Image when silence** and **Image when sound**.
3. Choose the two blink images if you made them.
4. Under **Audio source**, pick your microphone.
5. Talk normally and adjust **Reaction threshold**, which is how loud you need to be to count as speaking. It starts at -40 dB.

| What you see | What to change |
| --- | --- |
| The mouth opens when you aren't talking | Move the threshold toward 0 |
| The mouth stays closed when you talk | Move the threshold toward -60, and check the audio source |
| The mouth flickers between words | Raise **Smoothness** |

## Blinking

- **Blink interval (min)** and **(max)**: the time between blinks is picked at random from this range. The default is 2 to 6 seconds.
- **Blink duration**: how long the eyes stay closed. The default is 0.15 seconds. Above about 0.3 it looks sleepy.

## Movement

Silent and speaking can each have their own effect, with an intensity in pixels and a speed.

- **Vibe**: a steady bob with a slight sway
- **Drift**: slow floating
- **Shake**: fast jitter

Drift at 5 to 10 px while silent and Vibe at 10 px while speaking is a good first try.

## More moods

One source has two statuses, silent and speaking, each with a blink. For more, such as angry or sleepy, make a set of pictures for each mood and add one Image Reaction source per mood. In OBS, open **Settings > Hotkeys** to assign keys that show one and hide the others.

## If something looks wrong

- **Image Reaction isn't in the list of sources:** restart OBS. If you updated OBS recently, run the install command again.
- **The character is missing:** a file was moved or renamed. Choose it again in the source's properties.
- **The character jumps when it talks or blinks:** the pictures are different sizes or don't line up. See [Making a matching set](#making-a-matching-set).
