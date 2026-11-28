# TypeRush

TypeRush is a typing speed tester that runs in your terminal.
It adds a **Survive mode** on top of the classic words and time tests.


> [!CAUTION]
> The interface uses [nerd fonts](https://www.nerdfonts.com/) for its icons.
> If you don't have one installed, some icons will show up as random symbols.

## ☠ Survive mode

Type the whole passage **without a single mistake**. One wrong key ends the run.

- Pick it from the strip at the top of the typing screen (next to *words* and *time*)
- The passage length (15 / 30 / 60 / 120 words) is chosen the same way as in words mode
- The result screen tells you exactly where you slipped and how long your flawless streak was
- Your best streak is saved, and you get a **New best streak!** message when you beat it
- It always counts wrong keys, even if *Force correct* or the *master* difficulty is turned on

# Running it 🚀

You need Python 3.9 or newer.

```bash
pip install textual click requests platformdirs
python -m typerush
```

If you use [uv](https://docs.astral.sh/uv/), `uv run typerush` does the same.

Run the tests (they need no extra packages):

```bash
python -m unittest tests.test_survive_mode
```

# Features 🌟

- An interactive & beautiful UI
- Words, Time and Survive modes for typing
- Real-time comparison of speed carets
- Change styles/settings on the fly
- Multiple theme support
- Multiple language support
- Lots of options to tweak!

# Tweaks ⚙️

| Tweak           | Description                                                                  |
| --------------- | :--------------------------------------------------------------------------- |
| Blind mode      | You wouldn't be able to see your mistakes                                    |
| Capital Letters | Some letters in your tasks will be capitalized!                              |
| Caret Style     | Caret style matters!                                                         |
| Confidence mode | Are you sure you don't need backspace? Try this :)                           |
| Cursor Buddy    | Setup your cursor buddy to run along with you!                               |
| Difficulty      | Choose how strict it should be with your wrong keypresses                    |
| Force Correct   | You wouldn't be able to able to go on without cleaning your pool of mistakes |
| Min Accuracy    | Fall below this average accuracy and you fail!                               |
| Min Burst       | Fall below this average accuracy for even a word and you fail!               |
| Min Speed       | Fall below this average speed and you fail!                                  |
| Tab Reset       | Hey hey! You wanna reset already? I got ya!                                  |

# Credits 🙏
Rudra Dhole
Chhavi Singh
Dwij Prasad
Shruti Gupta
Atharva Shinde
Soham Mahadik



