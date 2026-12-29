"""
EduBloom - a study app for Grades 9-12 (Python + Kivy)

Features
- 6 subjects, each with Grade 9, 10, 11 and 12
- Instant Mode quizzes (feedback + explanation after every answer)
- Exam Mode (timed, review at the end)
- Study notes for each subject and grade
- Works offline, saves your results on the phone
- Add your own content: put a file called questions.json next to this file

questions.json format:
{
  "Physics": {
    "10": {
      "notes": "Your notes here...",
      "questions": [
        {"q": "Question?", "options": ["A", "B", "C", "D"], "answer": 0,
         "explanation": "Why A is correct."}
      ]
    }
  }
}
"answer" is the position of the correct option (0 = first option).
"""

import json
import os
import random
import time

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView

# ----------------------------------------------------------------- colors
FOREST = (0.07, 0.21, 0.14, 1)
LEAF = (0.18, 0.49, 0.31, 1)
SUN = (0.96, 0.70, 0.21, 1)
PAPER = (0.96, 0.98, 0.95, 1)
INK = (0.09, 0.15, 0.11, 1)
WHITE = (1, 1, 1, 1)
OPTION = (0.88, 0.93, 0.86, 1)
GOOD = (0.20, 0.62, 0.34, 1)
BAD = (0.80, 0.25, 0.22, 1)
PICKED = (0.96, 0.80, 0.45, 1)

SUBJECTS = [
    ("Mathematics", (0.29, 0.48, 0.88, 1), WHITE),
    ("Biology", (0.23, 0.66, 0.39, 1), WHITE),
    ("Chemistry", (0.64, 0.42, 0.85, 1), WHITE),
    ("Physics", (0.93, 0.42, 0.24, 1), WHITE),
    ("English", (0.89, 0.32, 0.50, 1), WHITE),
    ("Scholastic Aptitude Test", (0.91, 0.69, 0.19, 1), INK),
]
GRADES = ["9", "10", "11", "12"]
SECONDS_PER_QUESTION = 30

# --------------------------------------------------------- built-in content


def Q(q, options, answer, explanation):
    return {"q": q, "options": options, "answer": answer, "explanation": explanation}


_SAT = {
    "notes": (
        "SAT tips\n\n"
        "1. Read each question carefully and underline what is asked.\n"
        "2. For math, write the equation first, then solve step by step.\n"
        "3. For grammar, read the sentence aloud in your head.\n"
        "4. If stuck, remove wrong options and then guess. Never leave blanks."
    ),
    "questions": [
        Q("If 3x + 5 = 20, what is x?", ["3", "5", "7", "15"], 1,
          "Subtract 5: 3x = 15. Divide by 3: x = 5."),
        Q("Choose the correct sentence.",
          ["She don't like tea.", "She doesn't like tea.", "She not like tea.",
           "She doesn't likes tea."], 1,
          "With 'she', use 'doesn't' followed by the base verb 'like'."),
        Q("What is 20% of 150?", ["15", "20", "30", "45"], 2,
          "20% = 0.2, and 0.2 x 150 = 30."),
    ],
}

BUILTIN = {
    "Mathematics": {
        "9": {
            "notes": (
                "Linear equations\n\n"
                "A linear equation has variables with power 1, for example 2x + 3 = 11.\n\n"
                "Steps to solve:\n"
                "1. Move constants to one side: 2x = 11 - 3 = 8\n"
                "2. Divide by the coefficient: x = 4\n\n"
                "Slope-intercept form: y = mx + c\n"
                "m is the slope and c is where the line crosses the y-axis."
            ),
            "questions": [
                Q("Solve: 2x + 3 = 11", ["3", "4", "5", "8"], 1,
                  "2x = 11 - 3 = 8, so x = 4."),
                Q("What is the slope of y = 3x - 5?", ["-5", "3", "5", "-3"], 1,
                  "In y = mx + c, the slope m is the coefficient of x, which is 3."),
                Q("Solve the system x + y = 6 and x - y = 2.",
                  ["(2, 4)", "(4, 2)", "(3, 3)", "(5, 1)"], 1,
                  "Add the equations: 2x = 8, so x = 4. Then y = 6 - 4 = 2."),
            ],
        },
        "10": {
            "notes": (
                "Systems of linear equations\n\n"
                "Two lines can:\n"
                "- cross at one point: ONE solution\n"
                "- be parallel: NO solution\n"
                "- be the same line: INFINITELY MANY solutions\n\n"
                "Test: write both equations so the x and y coefficients can be compared.\n"
                "If the left sides are proportional but the right sides are not, there is no solution."
            ),
            "questions": [
                Q("Where do y = 2x + 1 and y = 4x + 3 meet?",
                  ["(1, 3)", "(-1, -1)", "(0, 1)", "(-1, 1)"], 1,
                  "2x + 1 = 4x + 3 gives x = -1, then y = -1."),
                Q("3x + y = 6 and 6x + 2y = 2 have...",
                  ["one solution", "no solution", "infinitely many solutions",
                   "two solutions"], 1,
                  "Divide the second by 2: 3x + y = 1. Same left side but 6 is not 1, so the lines are parallel."),
                Q("For x - y = 3 and 2x - 2y = k, which k gives infinitely many solutions?",
                  ["3", "6", "9", "0"], 1,
                  "Double the first equation: 2x - 2y = 6, so k = 6 makes them identical."),
            ],
        },
    },
    "Biology": {
        "9": {
            "notes": (
                "The cell\n\n"
                "The cell is the basic unit of life.\n"
                "- Nucleus: controls the cell and holds DNA\n"
                "- Mitochondria: release energy (the powerhouse)\n"
                "- Chloroplast: photosynthesis in plant cells\n"
                "- Cell membrane: controls what enters and leaves"
            ),
            "questions": [
                Q("What is the basic unit of life?", ["Atom", "Cell", "Organ", "Tissue"], 1,
                  "All living things are made of cells."),
                Q("Which part is called the powerhouse of the cell?",
                  ["Nucleus", "Ribosome", "Mitochondria", "Vacuole"], 2,
                  "Mitochondria release energy from food."),
                Q("Where does photosynthesis take place?",
                  ["Mitochondria", "Chloroplast", "Nucleus", "Cell wall"], 1,
                  "Chloroplasts contain chlorophyll, which captures light."),
            ],
        },
    },
    "Chemistry": {
        "9": {
            "notes": (
                "Atoms and elements\n\n"
                "- Atomic number = number of protons\n"
                "- Elements have symbols: Na (sodium), H (hydrogen), O (oxygen)\n"
                "- A compound has two or more elements joined, e.g. water H2O"
            ),
            "questions": [
                Q("What is the symbol of sodium?", ["S", "So", "Na", "Sn"], 2,
                  "The symbol Na comes from the Latin word natrium."),
                Q("The atomic number is the number of...",
                  ["neutrons", "protons", "electrons only", "molecules"], 1,
                  "Atomic number equals the number of protons in the nucleus."),
                Q("What is the formula of water?", ["HO", "H2O", "H2O2", "OH2O"], 1,
                  "Water has 2 hydrogen atoms and 1 oxygen atom."),
            ],
        },
    },
    "Physics": {
        "9": {
            "notes": (
                "Newton's first law (law of inertia)\n\n"
                "An object at rest stays at rest, and an object in motion keeps moving "
                "in a straight line at constant speed, unless a net force acts on it.\n\n"
                "Inertia is the resistance of an object to any change in its motion. "
                "More mass means more inertia.\n\n"
                "Example: passengers jerk forward when a bus brakes, because their "
                "bodies tend to keep moving."
            ),
            "questions": [
                Q("The tendency of an object to resist a change in its motion is...",
                  ["Force", "Inertia", "Friction", "Weight"], 1,
                  "This is the definition of inertia."),
                Q("If the net force on a moving object is zero, the object...",
                  ["stops at once", "speeds up", "moves at constant velocity",
                   "moves in a circle"], 2,
                  "Newton's first law: zero net force means constant velocity."),
                Q("Why do passengers lean forward when a bus brakes suddenly?",
                  ["Gravity", "Inertia", "Magnetism", "Air pressure"], 1,
                  "Their bodies tend to keep moving at the bus's old speed."),
            ],
        },
        "10": {
            "notes": (
                "Inertial frames and Newton's second law\n\n"
                "An inertial frame has no acceleration (rest or constant velocity). "
                "In it, Newton's first law holds.\n"
                "A frame that speeds up, slows down or turns is non-inertial.\n\n"
                "Second law: F = m x a"
            ),
            "questions": [
                Q("Which is an inertial frame?",
                  ["A braking train", "A train at constant velocity",
                   "A turning car", "A speeding-up bus"], 1,
                  "Only a frame with no acceleration is inertial."),
                Q("A 10 N net force acts on a 2 kg mass. What is the acceleration?",
                  ["2 m/s2", "5 m/s2", "20 m/s2", "0.2 m/s2"], 1,
                  "a = F / m = 10 / 2 = 5 m/s2."),
                Q("What is the SI unit of force?",
                  ["Joule", "Watt", "Newton", "Pascal"], 2,
                  "Force is measured in newtons (N)."),
            ],
        },
    },
    "English": {
        "9": {
            "notes": (
                "Verbs and tenses\n\n"
                "Simple past of regular verbs ends in -ed (walk, walked).\n"
                "Irregular verbs change form: go - went, see - saw, eat - ate.\n\n"
                "A noun names a person, place or thing: teacher, city, book."
            ),
            "questions": [
                Q("What is the past tense of 'go'?", ["goed", "gone", "went", "going"], 2,
                  "'Go' is irregular. Its simple past is 'went'."),
                Q("Which word is a noun?", ["quickly", "teacher", "run", "bright"], 1,
                  "A teacher is a person, so it is a noun."),
                Q("Choose the word closest in meaning to 'happy'.",
                  ["sad", "joyful", "angry", "tired"], 1,
                  "'Joyful' means feeling happiness."),
            ],
        },
    },
    "Scholastic Aptitude Test": {"11": _SAT, "12": _SAT},
}


def load_content():
    """Built-in content, plus anything in questions.json next to this file."""
    content = {s: dict(g) for s, g in BUILTIN.items()}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            extra = json.load(f)
        for subject, grades in extra.items():
            content.setdefault(subject, {})
            for grade, data in grades.items():
                content[subject][str(grade)] = data
    except (OSError, ValueError):
        pass
    return content


# ----------------------------------------------------------------- storage
class Store:
    def __init__(self, path):
        self.path = path
        self.data = {"attempts": []}
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            pass

    def add(self, attempt):
        self.data.setdefault("attempts", []).append(attempt)
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f)
        except OSError:
            pass

    def summary(self):
        attempts = self.data.get("attempts", [])
        if not attempts:
            return "No quizzes taken yet. Pick a subject to start."
        pct = [100 * a["score"] / a["total"] for a in attempts if a.get("total")]
        avg = round(sum(pct) / len(pct)) if pct else 0
        return "Quizzes completed: %d   Average score: %d%%" % (len(attempts), avg)


# ----------------------------------------------------------------- widgets
class WrapLabel(Label):
    def __init__(self, **kw):
        kw.setdefault("halign", "left")
        kw.setdefault("valign", "top")
        kw.setdefault("color", INK)
        kw.setdefault("font_size", sp(16))
        super().__init__(**kw)
        self.size_hint_y = None
        self.bind(width=lambda *_: setattr(self, "text_size", (self.width, None)))
        self.bind(texture_size=lambda *_: setattr(self, "height", self.texture_size[1] + dp(8)))


class Btn(Button):
    def __init__(self, bg=LEAF, fg=WHITE, **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = bg
        self.color = fg
        self.size_hint_y = None
        self.height = dp(54)
        self.font_size = sp(16)
        self.halign = "center"
        self.valign = "middle"
        self.bind(width=lambda *_: setattr(self, "text_size", (self.width - dp(20), None)))
        self.bind(texture_size=lambda *_: setattr(
            self, "height", max(dp(54), self.texture_size[1] + dp(24))))


def make_header(app, title, back):
    bar = BoxLayout(size_hint_y=None, height=dp(56), padding=dp(8), spacing=dp(8))
    with bar.canvas.before:
        Color(*FOREST)
        rect = Rectangle(pos=bar.pos, size=bar.size)
    bar.bind(pos=lambda w, v: setattr(rect, "pos", v),
             size=lambda w, v: setattr(rect, "size", v))
    if back:
        b = Button(text="< Back", size_hint_x=None, width=dp(84),
                   background_normal="", background_color=LEAF, color=WHITE)
        b.bind(on_release=lambda *_: app.go(back))
        bar.add_widget(b)
    bar.add_widget(Label(text=title, bold=True, font_size=sp(19), color=WHITE))
    return bar


class Page(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        self.box = BoxLayout(orientation="vertical")
        self.add_widget(self.box)

    def start(self, title, back):
        self.box.clear_widgets()
        self.box.add_widget(make_header(self.app, title, back))
        sv = ScrollView()
        inner = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10),
                          size_hint_y=None)
        inner.bind(minimum_height=inner.setter("height"))
        sv.add_widget(inner)
        self.box.add_widget(sv)
        return inner


# ----------------------------------------------------------------- screens
class HomePage(Page):
    def refresh(self):
        inner = self.start("EduBloom", None)
        inner.add_widget(WrapLabel(text="Learn, grow, bloom", font_size=sp(22),
                                   bold=True, color=FOREST))
        inner.add_widget(WrapLabel(text=self.app.store.summary(), color=LEAF))
        inner.add_widget(WrapLabel(text="Choose a subject", font_size=sp(18), bold=True))
        for name, bg, fg in SUBJECTS:
            b = Btn(text=name, bg=bg, fg=fg)
            b.bind(on_release=lambda _b, n=name: self.app.open_subject(n))
            inner.add_widget(b)


class GradePage(Page):
    def refresh(self):
        inner = self.start(self.app.subject, "home")
        inner.add_widget(WrapLabel(text="Which grade are you studying?",
                                   font_size=sp(18), bold=True))
        for g in GRADES:
            b = Btn(text="Grade " + g, bg=FOREST)
            b.bind(on_release=lambda _b, gg=g: self.app.open_grade(gg))
            inner.add_widget(b)


class MenuPage(Page):
    def refresh(self):
        app = self.app
        inner = self.start("%s - Grade %s" % (app.subject, app.grade), "grade")
        questions = app.questions()
        if questions:
            inner.add_widget(WrapLabel(
                text="%d questions available. Exam Mode gives you %d seconds per question."
                % (len(questions), SECONDS_PER_QUESTION), color=LEAF))
            b1 = Btn(text="Practice (Instant Mode)", bg=GOOD)
            b1.bind(on_release=lambda *_: app.start_quiz("instant"))
            b2 = Btn(text="Exam Mode (timed)", bg=FOREST)
            b2.bind(on_release=lambda *_: app.start_quiz("exam"))
            inner.add_widget(b1)
            inner.add_widget(b2)
        else:
            inner.add_widget(WrapLabel(
                text="No questions for this grade yet. Add some in questions.json."))
        b3 = Btn(text="Study notes", bg=SUN, fg=INK)
        b3.bind(on_release=lambda *_: app.go("notes"))
        inner.add_widget(b3)


class NotesPage(Page):
    def refresh(self):
        app = self.app
        inner = self.start("Notes: %s %s" % (app.subject, app.grade), "menu")
        notes = app.data().get("notes") or "No notes for this grade yet."
        inner.add_widget(WrapLabel(text=notes, font_size=sp(17)))


class QuizPage(Page):
    ev = None
    timer_lbl = None

    def begin(self, questions, mode):
        self.mode = mode
        self.qs = random.sample(questions, len(questions))
        self.i = 0
        self.results = []
        self.locked = False
        self.stop_timer()
        self.left = SECONDS_PER_QUESTION * len(self.qs) if mode == "exam" else 0
        if mode == "exam":
            self.ev = Clock.schedule_interval(self.tick, 1)
        self.show()

    def stop_timer(self):
        if self.ev:
            self.ev.cancel()
            self.ev = None

    def tick(self, dt):
        self.left -= 1
        if self.timer_lbl:
            self.timer_lbl.text = "Time left: %d:%02d" % divmod(max(self.left, 0), 60)
        if self.left <= 0:
            self.finish()

    def show(self):
        app = self.app
        q = self.qs[self.i]
        inner = self.start("%s - Grade %s" % (app.subject, app.grade), "menu")
        label = "Exam Mode" if self.mode == "exam" else "Instant Mode"
        inner.add_widget(WrapLabel(
            text="Question %d of %d  (%s)" % (self.i + 1, len(self.qs), label),
            color=LEAF, bold=True))
        self.timer_lbl = None
        if self.mode == "exam":
            self.timer_lbl = WrapLabel(
                text="Time left: %d:%02d" % divmod(max(self.left, 0), 60), color=BAD, bold=True)
            inner.add_widget(self.timer_lbl)
        inner.add_widget(WrapLabel(text=q["q"], font_size=sp(19), bold=True))
        order = list(enumerate(q["options"]))
        random.shuffle(order)
        self.btns = []
        for idx, text in order:
            b = Btn(text=text, bg=OPTION, fg=INK)
            b.idx = idx
            b.bind(on_release=self.pick)
            inner.add_widget(b)
            self.btns.append(b)
        self.fb = WrapLabel(text="", font_size=sp(16))
        inner.add_widget(self.fb)
        self.inner = inner
        self.locked = False

    def pick(self, btn):
        if self.locked:
            return
        self.locked = True
        q = self.qs[self.i]
        ok = btn.idx == q["answer"]
        self.results.append({
            "q": q["q"],
            "chosen": q["options"][btn.idx],
            "correct": q["options"][q["answer"]],
            "ok": ok,
            "explanation": q.get("explanation", ""),
        })
        if self.mode == "exam":
            btn.background_color = PICKED
            Clock.schedule_once(lambda dt: self.advance(), 0.3)
            return
        for b in self.btns:
            if b.idx == q["answer"]:
                b.background_color = GOOD
                b.color = WHITE
        if not ok:
            btn.background_color = BAD
            btn.color = WHITE
        self.fb.text = ("Correct! " if ok else "Not quite. ") + q.get("explanation", "")
        last = self.i + 1 >= len(self.qs)
        nxt = Btn(text="Finish" if last else "Next question", bg=FOREST)
        nxt.bind(on_release=lambda *_: self.advance())
        self.inner.add_widget(nxt)

    def advance(self):
        self.i += 1
        if self.i >= len(self.qs):
            self.finish()
        else:
            self.show()

    def finish(self):
        self.stop_timer()
        score = sum(1 for r in self.results if r["ok"])
        total = len(self.qs)
        app = self.app
        app.store.add({"subject": app.subject, "grade": app.grade, "mode": self.mode,
                       "score": score, "total": total, "time": int(time.time())})
        app.result_payload = (score, total, self.mode, list(self.results))
        app.go("result")


class ResultPage(Page):
    def refresh(self):
        app = self.app
        score, total, mode, results = app.result_payload
        pct = round(100 * score / total) if total else 0
        inner = self.start("Result", "menu")
        inner.add_widget(WrapLabel(text="%d / %d  (%d%%)" % (score, total, pct),
                                   font_size=sp(34), bold=True, color=FOREST))
        if pct >= 80:
            msg = "Excellent work!"
        elif pct >= 50:
            msg = "Good effort. Review the answers below and try again."
        else:
            msg = "Keep going. Read the notes, then try again."
        inner.add_widget(WrapLabel(text=msg, color=LEAF, bold=True))
        if total - len(results) > 0:
            inner.add_widget(WrapLabel(
                text="%d question(s) were not answered in time." % (total - len(results)),
                color=BAD))
        show = results if mode == "exam" else [r for r in results if not r["ok"]]
        if show:
            inner.add_widget(WrapLabel(
                text="Review" if mode == "exam" else "Questions to review",
                font_size=sp(18), bold=True))
        for r in show:
            mark = "Correct" if r["ok"] else "Wrong"
            text = "%s\nYour answer: %s (%s)\nCorrect answer: %s\n%s" % (
                r["q"], r["chosen"], mark, r["correct"], r["explanation"])
            inner.add_widget(WrapLabel(text=text, font_size=sp(15)))
        again = Btn(text="Try again", bg=GOOD)
        again.bind(on_release=lambda *_: app.start_quiz(mode))
        menu = Btn(text="Back to menu", bg=FOREST)
        menu.bind(on_release=lambda *_: app.go("menu"))
        inner.add_widget(again)
        inner.add_widget(menu)


# --------------------------------------------------------------------- app
BACK = {"grade": "home", "menu": "grade", "notes": "menu", "quiz": "menu", "result": "menu"}


class EduBloomApp(App):
    title = "EduBloom"
    subject = ""
    grade = ""
    result_payload = (0, 0, "instant", [])

    def build(self):
        Window.clearcolor = PAPER
        self.store = Store(os.path.join(self.user_data_dir, "progress.json"))
        self.content = load_content()
        self.sm = ScreenManager()
        self.home = HomePage(self, name="home")
        self.quiz = QuizPage(self, name="quiz")
        for page in (self.home, GradePage(self, name="grade"), MenuPage(self, name="menu"),
                     NotesPage(self, name="notes"), self.quiz, ResultPage(self, name="result")):
            self.sm.add_widget(page)
        self.home.refresh()
        Window.bind(on_keyboard=self.on_key)
        return self.sm

    # data helpers
    def data(self):
        return self.content.get(self.subject, {}).get(self.grade, {})

    def questions(self):
        return [q for q in self.data().get("questions", [])
                if isinstance(q, dict) and q.get("options")]

    # navigation
    def go(self, name):
        self.quiz.stop_timer()
        page = self.sm.get_screen(name)
        if hasattr(page, "refresh"):
            page.refresh()
        self.sm.current = name

    def open_subject(self, name):
        self.subject = name
        self.go("grade")

    def open_grade(self, grade):
        self.grade = grade
        self.go("menu")

    def start_quiz(self, mode):
        qs = self.questions()
        if not qs:
            return
        self.quiz.begin(qs, mode)
        self.sm.current = "quiz"

    def on_key(self, window, key, *args):
        if key == 27:  # Android back button
            back = BACK.get(self.sm.current)
            if back:
                self.go(back)
                return True
        return False


if __name__ == "__main__":
    EduBloomApp().run()
