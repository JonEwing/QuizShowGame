import pygame
import time
import tkinter as tk
import random
import json

class Questions:
    def load_questions(self):
        with open('questions.json') as f:
            d = json.load(f)
        self.all_questions = d['questions']

    def reset_questions(self):
        self.unused_questions = self.all_questions.copy()
        random.shuffle(self.unused_questions)

    def get_next_question(self):
        if not self.unused_questions:
            self.reset_questions()
        return self.unused_questions.pop()

    def check_answer(self, user_button, question):
        button_map = {11: 0, 7: 1, 3: 2, 1: 3}  # Red, Green, Yellow, Blue
        if user_button not in button_map:
            return None
        idx = button_map[user_button]
        correct = question['options'][idx].lower() == question['correct_answer'].lower()
        return idx, correct

class GameGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Speed Trivia")
        self.root.geometry("1920x1080")
        self.root.configure(background='black')

        # Configure rows and columns
        for r in range(3):
            self.root.grid_rowconfigure(r, weight=0)
        for r in range(3,6):
            self.root.grid_rowconfigure(r, weight=1)
        self.root.grid_rowconfigure(6, weight=0, minsize=100)  # bottom label
        for c in range(2):
            self.root.grid_columnconfigure(c, weight=1)

        self.score = 0
        self.total_time = 60
        self.max_question_time = 10
        self.keep_playing = False

        # Tkinter variables
        self.score_var = tk.StringVar(value="Score: 0")
        self.total_time_var = tk.StringVar(value="Time: 60")
        self.question_var = tk.StringVar(value="Press Red to Start")
        self.qtime_var = tk.StringVar(value="Question Time: 0")
        self.answers = [tk.StringVar(value="") for _ in range(4)]
        self.start_var = tk.StringVar(value="Press Red to Begin")

        # Top labels
        tk.Label(self.root, textvariable=self.total_time_var, bg='black', fg='white', font=("Helvetica", 50)).grid(row=0, column=0, sticky="nsew")
        tk.Label(self.root, textvariable=self.qtime_var, bg='black', fg='white', font=("Helvetica", 50)).grid(row=0, column=1, sticky="nsew")
        tk.Label(self.root, textvariable=self.score_var, bg='black', fg='white', font=("Helvetica", 50)).grid(row=1, column=0, columnspan=2, sticky="nsew")
        # Question label with wraplength and center
        tk.Label(self.root, textvariable=self.question_var, bg='black', fg='white', font=("Helvetica", 60),
                 wraplength=1500, justify="center").grid(row=2, column=0, columnspan=2, sticky="nsew")

        # Frame for answers
        self.answer_frame = tk.Frame(self.root, bg='black')
        self.answer_frame.grid(row=3, column=0, columnspan=2, rowspan=3, sticky="nsew", padx=50, pady=50)

        # Place four labels with equal size and text wrapping
        colors = ['red', 'green', '#BA8E23', 'blue']
        positions = [(0,0),(0,1),(1,0),(1,1)]
        self.answer_labels = []

        for i in range(4):
            lbl = tk.Label(self.answer_frame, textvariable=self.answers[i],
                           bg=colors[i], fg='white', font=("Helvetica", 60),
                           wraplength=400, justify="center")
            lbl.place(relx=positions[i][1]*0.5 + 0.02,
                      rely=positions[i][0]*0.5 + 0.02,
                      relwidth=0.46, relheight=0.46)
            self.answer_labels.append(lbl)

        # Start / game over label at bottom
        self.start_label = tk.Label(self.root, textvariable=self.start_var, bg="black", fg='white', font=("Helvetica", 50))
        self.start_label.grid(row=6, column=0, columnspan=2, sticky="nsew", pady=20)

        # Initialize Pygame
        pygame.init()
        self.joysticks = []
        for i in range(pygame.joystick.get_count()):
            js = pygame.joystick.Joystick(i)
            js.init()
            self.joysticks.append(js)
            print("Detected joystick:", js.get_name())

        self.questions = Questions()
        self.questions.load_questions()
        self.root.after(100, self.wait_for_start)
        self.root.mainloop()

    def wait_for_start(self):
        for event in pygame.event.get():
            if event.type == pygame.JOYBUTTONDOWN and event.button == 11:
                self.start_label.destroy()
                self.start_game()
                return
        self.root.after(50, self.wait_for_start)

    def start_game(self):
        self.score = 0
        self.keep_playing = True
        self.questions.reset_questions()  # reset unused questions
        self.start_time = time.time()
        self.next_question()

    def next_question(self):
        if not self.keep_playing:
            self.game_over()
            return
        if time.time() - self.start_time >= self.total_time:
            self.keep_playing = False
            self.game_over()
            return

        self.current_question = self.questions.get_next_question()
        self.current_question_start = time.time()
        self.current_question_score = self.max_question_time * 10
        self.update_gui()
        self.check_answer_loop()

    def check_answer_loop(self):
        if not self.keep_playing:
            return
        for event in pygame.event.get():
            if event.type == pygame.JOYBUTTONDOWN:
                idx, correct = self.questions.check_answer(event.button, self.current_question)
                if correct:
                    self.score += int(self.current_question_score)
                    self.next_question()
                else:
                    self.answer_labels[idx].configure(bg='darkred')
                    self.keep_playing = False
                    self.root.after(1000, self.game_over)
                return

        # Update timers
        q_elapsed = time.time() - self.current_question_start
        self.current_question_score = max(0, int((self.max_question_time - q_elapsed) * 10))
        total_elapsed = time.time() - self.start_time
        self.update_gui(qtime=int(self.current_question_score), ttime=int(self.total_time - total_elapsed))

        if q_elapsed >= self.max_question_time:
            self.keep_playing = False
            self.root.after(500, self.game_over)
        else:
            self.root.after(50, self.check_answer_loop)

    def update_gui(self, ttime=None, qtime=None):
        self.score_var.set(f"Score: {self.score}")
        if ttime is not None:
            self.total_time_var.set(f"Time: {ttime}")
        if qtime is not None:
            self.qtime_var.set(f"Question Time: {qtime}")
        self.question_var.set(self.current_question['question'])
        colors = ['red', 'green', '#BA8E23', 'blue']
        for i in range(4):
            self.answers[i].set(self.current_question['options'][i])
            self.answer_labels[i].configure(bg=colors[i])
        self.root.update()

    def game_over(self):
        self.keep_playing = False
        self.start_var.set(f"Game Over! Final Score: {self.score}. Press Red to Restart")
        self.start_label = tk.Label(self.root, textvariable=self.start_var, bg="black", fg='white', font=("Helvetica", 50))
        self.start_label.grid(row=6, column=0, columnspan=2, sticky="nsew", pady=20)
        self.root.after(100, self.wait_for_start)

if __name__ == "__main__":
    GameGUI()
