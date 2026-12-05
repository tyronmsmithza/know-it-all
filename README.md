# Know-It-All

A general-knowledge quiz game that runs in any browser and installs on your phone like an app.

**Play it:** https://tyronmsmithza.github.io/know-it-all/

On a phone, open the link and choose **Add to Home Screen** (iPhone: Share → Add to Home Screen; Android: menu → Install app). After the first visit it works offline.

## Game modes

### Solo
| Mode | How it plays |
|---|---|
| **The Climb** | 15 questions from easy to hard, up to 1,000,000 points. Safe levels at 1,000 and 32,000. Lifelines: 50:50, Crowd and Swap. Walk away whenever you like. |
| **Blitz** | 60 seconds, as many as you can. After five right in a row, every answer scores double. |
| **Full Wheel** | Spin a six-category wheel and collect every wedge before your three lives run out. |
| **The Chain** | Each right answer grows the chain (1 → 250). Bank it before a wrong answer breaks it. |

### With friends
| Mode | How it plays |
|---|---|
| **Face-Off** | Two players on one phone, each with a buzzer on their half of the screen. Fastest finger answers; a wrong answer hands over the steal. On a keyboard, A and L are the buzzers. |
| **Pass & Play** | 2 to 8 players take turns on one phone. First to the target wins. |
| **Tag** | One question per turn, then it passes to the next player. Games are kept on the phone. |
| **Live Room** | Coming soon: online rooms where everyone plays on their own phone. |

## Questions

- About 4,400 questions from [OpenTriviaQA](https://github.com/uberspot/OpenTriviaQA), filtered and mapped to the game's categories. Some lean American and a few are dated.
- 54 South Africa questions written for this game (`tools/originals.py`).

Eight categories: Geography, Entertainment, History, Arts & Literature, Science & Nature, Sport & Leisure, General Knowledge and South Africa. Switch them on or off from the home screen.

To rebuild `questions.json`, clone OpenTriviaQA next to this repo, then run:

```sh
python3 tools/parse.py ../OpenTriviaQA/categories   # writes otqa_raw.json
python3 tools/build.py                               # writes questions.json
```

(The scripts use absolute paths from the original build; edit the paths at the top if you run them elsewhere.)

## Project layout

```
index.html            the whole game (HTML, CSS and JavaScript in one file)
questions.json        question bank: [category, question, answer, [wrong×3], difficulty, source]
sw.js                 offline cache
manifest.webmanifest  install-as-app settings
icon*.png, icon.svg   app icons
tools/                scripts that build questions.json
```

No build step and no dependencies. Open `index.html` through any static web server.

## Licence

The game code is free to use and change. The question bank comes from OpenTriviaQA and is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), so `questions.json` must keep that licence and credit if you share it.
