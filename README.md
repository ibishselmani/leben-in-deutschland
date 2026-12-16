# Leben in Deutschland Trainer

Free practice app for the German citizenship test (Einbürgerungstest):
all 300 general questions + 10 questions for each of the 16 states,
test simulation (33 questions, 60 min), read aloud, topics and daily goal.
Works offline and can be installed on the phone ("Add to Home screen").

- Questions and pictures: official catalog, Anlage 1 of the
  Einbürgerungstestverordnung (gesetze-im-internet.de). Official texts are free
  to use (§ 5 UrhG).
- Answers were added by hand. If one looks wrong, check it on the official BAMF test page.
- No tracking, no login. Progress is saved only on your own phone.

Build: `python tools/build.py` (needs Pillow). Edit `src/app.html` and `questions.json`.
