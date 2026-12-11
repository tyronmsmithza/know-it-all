# Know-It-All

A general-knowledge quiz game that runs in any browser and installs on your phone like an app.

**Android app:** download **Know-It-All.apk** from the [latest release](https://github.com/tyronmsmithza/know-it-all/releases/latest) on your phone and install it.

**Play in a browser:** https://tyronmsmithza.github.io/know-it-all/ (on iPhone: Share → Add to Home Screen). After the first visit it works offline.

## Game modes

### Solo
| Mode | How it plays |
|---|---|
| **The Climb** | 15 questions that start very easy and get harder every three rungs (five levels on a fixed scale), up to 1,000,000 points. Safe levels at 1,000 and 32,000. Lifelines: 50:50, Crowd and Swap. Walk away whenever you like. |
| **Blitz** | 60 seconds, as many as you can. After five right in a row, every answer scores double. |
| **Full Wheel** | Spin a six-category wheel and collect every wedge before your three lives run out. |
| **The Chain** | Each right answer grows the chain (1 → 250). Bank it before a wrong answer breaks it. |

### With friends
| Mode | How it plays |
|---|---|
| **Face-Off** | Two players on one phone, each with a buzzer on their half of the screen. Fastest finger answers; a wrong answer hands over the steal. On a keyboard, A and L are the buzzers. |
| **Pass & Play** | 2 to 8 players take turns on one phone. First to the target wins. |
| **Tag** | One question per turn, then it tags the next player, each on their own phone. Games run over days; join with a 5-letter code. |
| **Live Room** | Everyone on their own phone, in the room or remote. The host gets a 4-letter code. Buzz & shout: first buzz (by server time) answers out loud and the host judges. Tap it: everyone picks; the fastest right answer scores double. |

## Standard and Kids

Every player picks **Standard** (16 and over) or **Kids** (under 16).

- **This phone:** the first time the app opens it asks who's playing; switch any time at the top of the Play screen. Solo games, levels and records are kept separately for each.
- **Pass & Play, Face-Off and Tag:** tap **Kids** next to any player under 16. In Pass & Play and Tag each player gets their own kind of question on their turn; in Face-Off, if either player is Kids, both get kids questions.
- **Live Room:** players choose when they join. The host picks Standard, Kids, or **Match players**: Standard if everyone is 16+, Kids if everyone is under 16, alternating if it's a family game.

The kids set (`tools/kids.py` and `tools/kids2.py`, 400 questions, 50 per category) is written for ages 8 to 15: things children know from school, animals, space, sport, family films and games, and South Africa, with nothing violent, scary or adult. Kids questions have their own difficulty ratings and each kid gets their own skill rating, so the game adapts to them separately.

## Difficulty that adapts

Every answer is tracked on the phone. Each question has a difficulty rating and each player has a skill rating, like chess ratings:

- Get a question right and your rating goes up. Miss one and the question is rated harder for next time.
- Solo modes serve questions you should get right about 70–80% of the time. The Climb is the exception: it always climbs from very easy to very hard, whatever your level.
- Pass & Play, Face-Off and Tag track a rating for each player name, so a quiz buff and a casual player each get questions that suit them.
- The home screen shows your level (Rookie, Contender, Sharp, Brainbox, Know-It-All), your accuracy by category and your toughest questions.

The bank starts with a rough difficulty estimate based on how familiar the words and names in each question and answer are. Ratings improve the more people play.

## Online play

Live Room, cross-phone Tag and the shared difficulty stats use a free [Firebase](https://firebase.google.com) project (`know-it-all-5f931`): guest sign-in plus a Realtime Database in Belgium. `online.js` connects the game to it. Who may read and write what is set by `database.rules.json` (paste it into Firebase console → Realtime Database → Rules if you change it):

- **Rooms** (`rooms/<code>`): only the host can change the game state; each player can only write their own buzz and answer. Rooms are deleted when the host leaves.
- **Tag games** (`tags/<code>`): anyone signed in who knows the code can play.
- **Stats** (`stats/<id>`): everyone's results feed the question difficulty; each player only writes their own.

Offline, everything except Live Room still works, and new Tag games stay on the phone.

## Questions

- About 13,400 questions from [OpenTriviaQA](https://github.com/uberspot/OpenTriviaQA) (Entertainment and General Knowledge capped at 3,000 each so obscure TV trivia doesn't dominate). The most familiar questions in each category were kept, imperial units were converted to metric (and questions that couldn't be converted cleanly were dropped). Some still lean American.
- 54 South Africa questions written for this game (`tools/originals.py`).
- 150 hand-picked Climb ladder questions in five fixed levels (`tools/ladder.py`).
- 400 kids questions (`tools/kids.py`, `tools/kids2.py`).

Eight categories: Geography, Entertainment, History, Arts & Literature, Science & Nature, Sport & Leisure, General Knowledge and South Africa. Switch them on or off from the home screen.

To rebuild `questions.json`, clone OpenTriviaQA next to this repo, then run:

```sh
python3 tools/parse.py ../OpenTriviaQA/categories   # writes otqa_raw.json
python3 tools/build.py                               # writes questions.json
```

Run both from the repo root. `build.py` needs `pip install wordfreq`; it uses `tools/metric.py` for the unit conversion.

## The Android app

Every push to `main` runs `.github/workflows/android.yml` on GitHub. It wraps the game in a native Android app with [Capacitor](https://capacitorjs.com), builds the APK and publishes it as a new release (v1.0.<build number>).

- **Signing:** add a repository secret named `KIA_KEY` (Settings → Secrets and variables → Actions) holding a long password you choose. The first signed build creates the app's signing key, encrypts it with that password and saves it as `signing/know-it-all.keystore.enc`. Later builds reuse it, so each new version installs over the last one and keeps your progress. Without the secret the workflow builds a test version with a throwaway key.
- **Icons and splash screen** are generated from the images in `assets/`.
- **To rebuild without changing anything:** Actions tab → Android app → Run workflow.

## Project layout

```
index.html            the whole game (HTML, CSS and JavaScript in one file)
questions.json        question bank: [category, question, answer, [wrong×3], tier 1-3, source, starting rating]
sw.js                 offline cache
manifest.webmanifest  install-as-app settings
icon*.png, icon.svg   app icons
online.js             online play: Firebase connection for Live Room, Tag and shared stats
vendor/firebase/      Firebase SDK (Apache 2.0)
database.rules.json   Firebase database security rules
fonts/                bundled fonts (SIL Open Font License) so everything works offline
assets/               app icon and splash images for the Android build
signing/              encrypted Android signing key (created by the first signed build)
package.json          Capacitor, used only by the Android build
capacitor.config.json Android app id, name and colours
.github/workflows/    the Android build
tools/                scripts that build questions.json
```

No build step and no dependencies. Open `index.html` through any static web server.

## Licence

The game code is free to use and change. The question bank comes from OpenTriviaQA and is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), so `questions.json` must keep that licence and credit if you share it.
