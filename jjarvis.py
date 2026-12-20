import os
import ast
import json
import operator
import threading
import webbrowser
from urllib.parse import quote_plus
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget


# ==================================================
# MART JARVIS AI PRO
# ==================================================

APP_NAME = "MART JARVIS AI PRO"
MODEL = "gpt-4.1-mini"
API_URL = "https://api.openai.com/v1/responses"

BG = (0.055, 0.065, 0.085, 1)
PANEL = (0.10, 0.115, 0.15, 1)
BLUE = (0.20, 0.43, 0.85, 1)
WHITE = (0.94, 0.96, 1, 1)
GREY = (0.65, 0.70, 0.78, 1)

Window.clearcolor = BG
Window.softinput_mode = "resize"


# ==================================================
# SAFE CALCULATOR
# ==================================================

def calculate(expression):

    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def evaluate(node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):

            operation = allowed.get(type(node.op))

            if not operation:
                raise ValueError("Unsupported operation")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Power is too large")

            result = operation(left, right)

            if abs(result) > 10**15:
                raise ValueError("Result is too large")

            return result

        if isinstance(node, ast.UnaryOp):

            operation = allowed.get(type(node.op))

            if not operation:
                raise ValueError("Unsupported operation")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)


# ==================================================
# MAIN APPLICATION
# ==================================================

class JarvisApp(App):

    def build(self):

        self.title = APP_NAME

        self.data_folder = self.user_data_dir
        os.makedirs(self.data_folder, exist_ok=True)

        self.settings_file = os.path.join(
            self.data_folder, "settings.json"
        )

        self.notes_file = os.path.join(
            self.data_folder, "notes.json"
        )

        self.tasks_file = os.path.join(
            self.data_folder, "tasks.json"
        )

        self.history_file = os.path.join(
            self.data_folder, "history.json"
        )

        self.settings = self.load_json(self.settings_file, {})
        self.notes = self.load_json(self.notes_file, [])
        self.tasks = self.load_json(self.tasks_file, [])
        self.history = self.load_json(self.history_file, [])

        self.education_mode = False
        self.last_answer = "Hello. I am MART JARVIS."

        self.notifications = [
            "Welcome to MART JARVIS AI PRO.",
            "Your assistant is ready."
        ]

        self.root_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(10)
        )

        self.header = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )

        self.header.add_widget(Label(
            text="[b]MART JARVIS[/b]",
            markup=True,
            color=WHITE,
            font_size="20sp",
            halign="left"
        ))

        self.header.add_widget(
            self.make_button(
                "🔔",
                self.show_notifications,
                width=dp(55)
            )
        )

        self.root_layout.add_widget(self.header)

        self.content = BoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )

        self.root_layout.add_widget(self.content)

        self.navigation = GridLayout(
            cols=4,
            size_hint_y=None,
            height=dp(55),
            spacing=dp(5)
        )

        self.navigation.add_widget(
            self.make_button("Home", self.show_home)
        )

        self.navigation.add_widget(
            self.make_button("Chat", self.show_chat)
        )

        self.navigation.add_widget(
            self.make_button("Tools", self.show_tools)
        )

        self.navigation.add_widget(
            self.make_button("Settings", self.show_settings)
        )

        self.root_layout.add_widget(self.navigation)

        self.show_home()

        return self.root_layout

    # ==================================================
    # STORAGE
    # ==================================================

    def load_json(self, filename, default):

        try:
            with open(filename, "r", encoding="utf-8") as file:
                return json.load(file)
        except Exception:
            return default

    def save_json(self, filename, data):

        try:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=2)
        except Exception as error:
            print("Save error:", error)

    # ==================================================
    # INTERFACE HELPERS
    # ==================================================

    def make_button(self, text, callback, width=None):

        button = Button(
            text=text,
            size_hint_x=None if width else 1,
            width=width or 0,
            size_hint_y=None,
            height=dp(45),
            background_normal="",
            background_color=PANEL,
            color=WHITE,
            font_size="14sp"
        )

        button.bind(on_release=callback)

        return button

    def make_input(self, hint, multiline=False, height=48):

        return TextInput(
            hint_text=hint,
            multiline=multiline,
            size_hint_y=None,
            height=dp(height),
            background_normal="",
            background_active="",
            background_color=PANEL,
            foreground_color=WHITE,
            hint_text_color=GREY,
            cursor_color=WHITE,
            padding=dp(12)
        )

    def clear_content(self):
        self.content.clear_widgets()

    def make_title(self, text):

        return Label(
            text=f"[b]{text}[/b]",
            markup=True,
            color=WHITE,
            font_size="21sp",
            size_hint_y=None,
            height=dp(42)
        )

    def show_message(self, title, message):

        popup = Popup(
            title=title,
            content=Label(
                text=message,
                color=WHITE
            ),
            size_hint=(0.88, 0.45)
        )

        popup.open()

    # ==================================================
    # HOME
    # ==================================================

    def show_home(self, *args):

        self.clear_content()

        self.content.add_widget(
            Widget(size_hint_y=None, height=dp(12))
        )

        self.content.add_widget(Label(
            text="[b]Hello. I am MART JARVIS.[/b]\nYour personal AI assistant.",
            markup=True,
            color=WHITE,
            font_size="20sp",
            halign="center",
            size_hint_y=None,
            height=dp(75)
        ))

        self.search_input = self.make_input(
            "Search anything or ask MART JARVIS...",
            height=52
        )

        self.content.add_widget(self.search_input)

        search_row = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )

        search_row.add_widget(
            self.make_button("Search", self.perform_search)
        )

        search_row.add_widget(
            self.make_button("Ask AI", self.ask_from_home)
        )

        self.content.add_widget(search_row)

        self.content.add_widget(Label(
            text="[b]NOTIFICATIONS[/b]",
            markup=True,
            color=WHITE,
            size_hint_y=None,
            height=dp(30),
            halign="left"
        ))

        notification_text = "\n".join(
            "• " + item for item in self.notifications[-3:]
        )

        self.content.add_widget(Label(
            text=notification_text,
            color=GREY,
            size_hint_y=None,
            height=dp(75),
            halign="left",
            valign="middle"
        ))

        self.content.add_widget(self.make_title("QUICK ACTIONS"))

        actions = GridLayout(
            cols=2,
            spacing=dp(8),
            size_hint_y=None,
            height=dp(110)
        )

        actions.add_widget(
            self.make_button("Education", self.toggle_education)
        )

        actions.add_widget(
            self.make_button("Calculator", self.show_calculator)
        )

        actions.add_widget(
            self.make_button("My Notes", self.show_notes)
        )

        actions.add_widget(
            self.make_button("My Tasks", self.show_tasks)
        )

        self.content.add_widget(actions)
        self.content.add_widget(Widget())

    def perform_search(self, *args):

        query = self.search_input.text.strip()

        if not query:
            self.show_message("Search", "Type something to search.")
            return

        url = "https://www.google.com/search?q=" + quote_plus(query)

        try:
            webbrowser.open(url)
            self.notifications.append("Google search opened.")
        except Exception as error:
            self.show_message("Search error", str(error))

    def ask_from_home(self, *args):

        question = self.search_input.text.strip()

        if not question:
            self.show_message("MART JARVIS", "Type your question first.")
            return

        self.show_chat()
        self.chat_input.text = question
        self.send_message()

    # ==================================================
    # CHAT
    # ==================================================

    def show_chat(self, *args):

        self.clear_content()

        self.content.add_widget(self.make_title("MART JARVIS CHAT"))

        self.chat_scroll = ScrollView(
            do_scroll_x=False
        )

        self.chat_messages = GridLayout(
            cols=1,
            spacing=dp(10),
            size_hint_y=None,
            padding=dp(5)
        )

        self.chat_messages.bind(
            minimum_height=self.chat_messages.setter("height")
        )

        self.chat_scroll.add_widget(self.chat_messages)
        self.content.add_widget(self.chat_scroll)

        for item in self.history[-30:]:

            self.add_chat_message(
                item.get("role", "assistant"),
                item.get("text", "")
            )

        self.chat_input = self.make_input(
            "Type your question here...",
            height=55
        )

        self.content.add_widget(self.chat_input)

        controls = GridLayout(
            cols=3,
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6)
        )

        controls.add_widget(
            self.make_button("Send", self.send_message)
        )

        controls.add_widget(
            self.make_button("Speak", self.speak_last_answer)
        )

        controls.add_widget(
            self.make_button("Clear", self.clear_chat)
        )

        self.content.add_widget(controls)

    def add_chat_message(self, role, message):

        name = "YOU" if role == "user" else "MART JARVIS"

        label = Label(
            text=f"[b]{name}[/b]\n{message}",
            markup=True,
            color=WHITE,
            size_hint_y=None,
            halign="left",
            valign="middle"
        )

        label.bind(
            texture_size=lambda instance, size:
            setattr(instance, "height", size[1] + dp(18))
        )

        label.text_size = (Window.width - dp(55), None)

        self.chat_messages.add_widget(label)

        Clock.schedule_once(
            lambda dt: setattr(self.chat_scroll, "scroll_y", 0),
            0.1
        )

    def send_message(self, *args):

        question = self.chat_input.text.strip()

        if not question:
            return

        self.chat_input.text = ""

        self.add_chat_message("user", question)

        self.history.append({
            "role": "user",
            "text": question
        })

        self.save_json(self.history_file, self.history)

        self.add_chat_message("assistant", "Thinking...")

        threading.Thread(
            target=self.get_answer,
            args=(question,),
            daemon=True
        ).start()

    def get_answer(self, question):

        answer = None
        api_key = self.settings.get("api_key", "").strip()

        if api_key:

            try:
                import requests

                instructions = (
                    "You are MART JARVIS AI PRO, a helpful educational "
                    "and general-purpose assistant. Explain clearly."
                )

                if self.education_mode:
                    instructions += (
                        " Education mode is ON. Teach step by step, "
                        "give examples, and check understanding."
                    )

                response = requests.post(
                    API_URL,
                    headers={
                        "Authorization": "Bearer " + api_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": MODEL,
                        "instructions": instructions,
                        "input": question,
                        "max_output_tokens": 1200
                    },
                    timeout=45
                )

                if response.status_code == 200:

                    data = response.json()
                    parts = []

                    for item in data.get("output", []):

                        if item.get("type") == "message":

                            for part in item.get("content", []):

                                if part.get("type") == "output_text":
                                    parts.append(part.get("text", ""))

                    answer = "\n".join(parts).strip()

                    if not answer:
                        answer = "The online service returned no text."

                elif response.status_code == 401:

                    answer = "Your API key was rejected. Check Settings."

                elif response.status_code == 429:

                    answer = (
                        "The online service is rate-limited or has "
                        "insufficient available quota. Check your API usage."
                    )

                else:

                    answer = (
                        "Online service error: HTTP "
                        + str(response.status_code)
                        + "\n"
                        + response.text[:500]
                    )

            except Exception as error:

                answer = (
                    "I could not connect online.\n\n"
                    + self.offline_answer(question)
                    + "\n\nConnection detail: "
                    + str(error)
                )

        else:

            answer = self.offline_answer(question)

        Clock.schedule_once(
            lambda dt: self.finish_answer(answer)
        )

    def finish_answer(self, answer):

        if self.chat_messages.children:

            last = self.chat_messages.children[0]

            if isinstance(last, Label) and "Thinking..." in last.text:
                self.chat_messages.remove_widget(last)

        self.add_chat_message("assistant", answer)

        self.history.append({
            "role": "assistant",
            "text": answer
        })

        self.save_json(self.history_file, self.history)

        self.last_answer = answer

    def clear_chat(self, *args):

        self.history = []
        self.save_json(self.history_file, self.history)
        self.show_chat()

    # ==================================================
    # OFFLINE ANSWERS
    # ==================================================

    def offline_answer(self, question):

        q = question.lower().strip()

        if q in ["hi", "hello", "hey"]:

            return (
                "Hello! I am MART JARVIS. "
                "Ask me a question or choose a tool."
            )

        if "your name" in q or "who are you" in q:

            return (
                "I am MART JARVIS AI PRO, your personal assistant."
            )

        if "what can you do" in q:

            return (
                "I can help with basic offline questions, calculations, "
                "notes, tasks, web searches and saved chat history. "
                "Connect an API key for advanced online AI answers."
            )

        if "education" in q or "teach me" in q:

            return (
                "I can help you study. Choose a subject and topic. "
                "With an online AI connection, I can provide "
                "more detailed lessons and examples."
            )

        if "time" in q:

            return (
                "The device time is "
                + datetime.now().strftime("%I:%M %p")
            )

        return (
            "I am using basic offline mode. I do not have a full "
            "offline AI model installed, so I cannot reliably answer "
            "every subject without an internet connection and API key.\n\n"
            "You can still use my calculator, notes, tasks and web search."
        )

    # ==================================================
    # EDUCATION
    # ==================================================

    def toggle_education(self, *args):

        self.education_mode = not self.education_mode

        if self.education_mode:

            self.notifications.append("Education mode enabled.")

            self.show_message(
                "Education",
                "Education mode is ON. Ask a learning question."
            )

        else:

            self.notifications.append("Education mode disabled.")

            self.show_message(
                "Education",
                "Education mode is OFF."
            )

    # ==================================================
    # TOOLS MENU - INCLUDED FIX
    # ==================================================

    def show_tools(self, *args):

        self.clear_content()

        self.content.add_widget(
            self.make_title("MART JARVIS TOOLS")
        )

        self.content.add_widget(
            self.make_button("Calculator", self.show_calculator)
        )

        self.content.add_widget(
            self.make_button("My Notes", self.show_notes)
        )

        self.content.add_widget(
            self.make_button("My Tasks", self.show_tasks)
        )

        self.content.add_widget(
            self.make_button("Notifications", self.show_notifications)
        )

        self.content.add_widget(
            self.make_button("Back Home", self.show_home)
        )

    # ==================================================
    # CALCULATOR
    # ==================================================

    def show_calculator(self, *args):

        self.clear_content()

        self.content.add_widget(self.make_title("MART CALCULATOR"))

        self.calc_input = self.make_input(
            "Enter calculation, e.g. 25 * 4",
            height=55
        )

        self.content.add_widget(self.calc_input)

        self.calc_result = Label(
            text="Result will appear here.",
            color=WHITE,
            font_size="20sp",
            size_hint_y=None,
            height=dp(55)
        )

        self.content.add_widget(self.calc_result)

        buttons = [
            "7", "8", "9", "/",
            "4", "5", "6", "*",
            "1", "2", "3", "-",
            "0", ".", "(", ")",
            "C", "DEL", "%", "+"
        ]

        grid = GridLayout(
            cols=4,
            spacing=dp(6)
        )

        for value in buttons:

            grid.add_widget(
                self.make_button(
                    value,
                    lambda instance, v=value: self.calc_press(v)
                )
            )

        self.content.add_widget(grid)

        self.content.add_widget(
            self.make_button("=", self.calculate_result)
        )

        self.content.add_widget(
            self.make_button("Back", self.show_home)
        )

    def calc_press(self, value):

        current = self.calc_input.text

        if value == "C":

            self.calc_input.text = ""

        elif value == "DEL":

            self.calc_input.text = current[:-1]

        else:

            self.calc_input.text += value

    def calculate_result(self, *args):

        try:

            result = calculate(self.calc_input.text)

            self.calc_result.text = str(result)
            self.calc_input.text = str(result)

        except Exception as error:

            self.calc_result.text = "Error: " + str(error)

    # ==================================================
    # NOTES
    # ==================================================

    def show_notes(self, *args):

        self.clear_content()

        self.content.add_widget(self.make_title("MY NOTES"))

        self.note_input = self.make_input(
            "Write a note...",
            multiline=True,
            height=110
        )

        self.content.add_widget(self.note_input)

        self.content.add_widget(
            self.make_button("Save Note", self.save_note)
        )

        self.content.add_widget(
            self.make_button("Delete All Notes", self.delete_notes)
        )

        scroll = ScrollView()

        note_list = GridLayout(
            cols=1,
            spacing=dp(8),
            size_hint_y=None
        )

        note_list.bind(
            minimum_height=note_list.setter("height")
        )

        for index, note in enumerate(self.notes):

            note_list.add_widget(Label(
                text=str(index + 1) + ". " + note,
                color=WHITE,
                size_hint_y=None,
                height=dp(65),
                halign="left"
            ))

        scroll.add_widget(note_list)
        self.content.add_widget(scroll)

    def save_note(self, *args):

        note = self.note_input.text.strip()

        if not note:
            self.show_message("Notes", "Write a note first.")
            return

        self.notes.append(note)
        self.save_json(self.notes_file, self.notes)
        self.show_notes()

    def delete_notes(self, *args):

        self.notes = []
        self.save_json(self.notes_file, self.notes)
        self.show_notes()

    # ==================================================
    # TASKS
    # ==================================================

    def show_tasks(self, *args):

        self.clear_content()

        self.content.add_widget(self.make_title("MY TASKS"))

        self.task_input = self.make_input(
            "Enter a task...",
            height=52
        )

        self.content.add_widget(self.task_input)

        self.content.add_widget(
            self.make_button("Add Task", self.add_task)
        )

        self.content.add_widget(
            self.make_button("Clear Tasks", self.clear_tasks)
        )

        scroll = ScrollView()

        task_list = GridLayout(
            cols=1,
            spacing=dp(8),
            size_hint_y=None
        )

        task_list.bind(
            minimum_height=task_list.setter("height")
        )

        for index, task in enumerate(self.tasks):

            status = "DONE" if task.get("done") else "PENDING"

            row = BoxLayout(
                size_hint_y=None,
                height=dp(48),
                spacing=dp(5)
            )

            row.add_widget(Label(
                text=f"{task['text']} [{status}]",
                color=WHITE
            ))

            row.add_widget(
                self.make_button(
                    "✓",
                    lambda instance, i=index: self.complete_task(i),
                    width=dp(48)
                )
            )

            task_list.add_widget(row)

        scroll.add_widget(task_list)
        self.content.add_widget(scroll)

    def add_task(self, *args):

        task = self.task_input.text.strip()

        if not task:
            return

        self.tasks.append({
            "text": task,
            "done": False
        })

        self.save_json(self.tasks_file, self.tasks)

        self.notifications.append("A new task was added.")

        self.show_tasks()

    def complete_task(self, index):

        self.tasks[index]["done"] = True

        self.save_json(self.tasks_file, self.tasks)

        self.show_tasks()

    def clear_tasks(self, *args):

        self.tasks = []

        self.save_json(self.tasks_file, self.tasks)

        self.show_tasks()

    # ==================================================
    # NOTIFICATIONS
    # ==================================================

    def show_notifications(self, *args):

        self.clear_content()

        self.content.add_widget(
            self.make_title("NOTIFICATIONS")
        )

        scroll = ScrollView()

        items = GridLayout(
            cols=1,
            spacing=dp(10),
            size_hint_y=None
        )

        items.bind(
            minimum_height=items.setter("height")
        )

        for message in reversed(self.notifications):

            items.add_widget(Label(
                text="🔔  " + message,
                color=WHITE,
                size_hint_y=None,
                height=dp(55),
                halign="left"
            ))

        scroll.add_widget(items)

        self.content.add_widget(scroll)

        self.content.add_widget(
            self.make_button(
                "Clear Notifications",
                self.clear_notifications
            )
        )

        self.content.add_widget(
            self.make_button("Back Home", self.show_home)
        )

    def clear_notifications(self, *args):

        self.notifications = []

        self.show_notifications()

    # ==================================================
    # SETTINGS
    # ==================================================

    def show_settings(self, *args):

        self.clear_content()

        self.content.add_widget(
            self.make_title("SETTINGS")
        )

        self.content.add_widget(Label(
            text="OpenAI API key",
            color=WHITE,
            size_hint_y=None,
            height=dp(30)
        ))

        self.api_input = TextInput(
            text=self.settings.get("api_key", ""),
            hint_text="Paste your API key here",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_active="",
            background_color=PANEL,
            foreground_color=WHITE,
            hint_text_color=GREY
        )

        self.content.add_widget(self.api_input)

        self.content.add_widget(
            self.make_button("Save API Key", self.save_api_key)
        )

        self.content.add_widget(
            self.make_button("Test Connection", self.test_connection)
        )

        self.content.add_widget(Label(
            text=(
                "Your API key is stored locally on this device.\n"
                "Never share your key or publish it inside an APK."
            ),
            color=GREY,
            size_hint_y=None,
            height=dp(65)
        ))

        self.content.add_widget(
            self.make_button("Back Home", self.show_home)
        )

    def save_api_key(self, *args):

        key = self.api_input.text.strip()

        self.settings["api_key"] = key

        self.save_json(self.settings_file, self.settings)

        self.notifications.append("API settings saved.")

        self.show_message(
            "Settings",
            "Your API key has been saved on this device."
        )

    def test_connection(self, *args):

        key = self.api_input.text.strip()

        if not key:

            self.show_message(
                "Connection",
                "Enter your API key first."
            )

            return

        self.settings["api_key"] = key
        self.save_json(self.settings_file, self.settings)

        self.show_message(
            "Connection",
            "Testing connection. Please wait."
        )

        threading.Thread(
            target=self.connection_worker,
            args=(key,),
            daemon=True
        ).start()

    def connection_worker(self, key):

        try:

            import requests

            response = requests.post(
                API_URL,
                headers={
                    "Authorization": "Bearer " + key,
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "input": "Reply with: Connection successful.",
                    "max_output_tokens": 30
                },
                timeout=30
            )

            if response.status_code == 200:

                message = (
                    "Connection successful. "
                    "MART JARVIS is online."
                )

            elif response.status_code == 401:

                message = "Invalid API key. Check your key."

            elif response.status_code == 429:

                message = (
                    "Rate limit or quota problem. "
                    "Check your API usage."
                )

            else:

                message = (
                    "Connection failed. HTTP "
                    + str(response.status_code)
                    + "\n"
                    + response.text[:300]
                )

        except Exception as error:

            message = "Connection error: " + str(error)

        Clock.schedule_once(
            lambda dt: self.show_message(
                "Connection Test",
                message
            )
        )

    # ==================================================
    # VOICE OUTPUT
    # ==================================================

    def speak_last_answer(self, *args):

        answer = self.last_answer

        try:

            from plyer import tts

            tts.speak(answer)

        except Exception:

            self.show_message(
                "Voice",
                "Text-to-speech is not available. "
                "Check whether Android text-to-speech is enabled."
            )

    # ==================================================
    # APP EVENTS
    # ==================================================

    def on_start(self):

        self.notifications.append("MART JARVIS started.")

    def on_pause(self):

        return True


# ==================================================
# START MART JARVIS
# ==================================================

if __name__ == "__main__":
    JarvisApp().run()