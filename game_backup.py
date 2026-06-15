import pygame
import time
import tkinter as tk
import random
import json

class questions():
    
    def load_questions(self):
        with open('questions.json') as f:
            d = json.load(f)
        self.questions = d['questions']

    def get_random_question(self):
        """Selects and returns a random question from the provided list."""
        return random.choice(self.questions)
    
    def check_answer(self, user_answer, question):
        """Checks if the user's answer is correct."""
        if user_answer == 11:
            final_answer = question['options'][0]
        elif user_answer == 7:
            final_answer = question['options'][1]
        elif user_answer == 3:
            final_answer = question['options'][2]
        elif user_answer== 1:
            final_answer = question['options'][3]
        
        if final_answer.lower() == question["correct_answer"].lower():
            return 1
        else:
            return 2
    
    def print_question(self, question):
        print()
        print(question['question'])
        print('Green: ' + question['options'][0])
        print('Red: ' + question['options'][1])
        print('Yellow: ' + question['options'][2])
        print('Blue: ' + question['options'][3])
        
class gui():

    # Create the root window
    def instance(self):
        self.root = tk.Tk()
        self.root.title("Speed Trivia")
        self.root.geometry("2400x1200")
        self.root.configure(background='black')
        self.root.grid_rowconfigure((0,1,2,3,4), weight=1) 
        self.root.grid_columnconfigure((1,3), weight=5) 
        self.root.grid_columnconfigure((0,2,4), weight=1) 

        self.score = 0

        # Create a label

        self.score = tk.StringVar()
        self.score.set("Score")
        label_score = tk.Label(self.root,textvariable = self.score, bg="black", fg='white', font=("Helvetica", 50))
        label_score.grid(column=1, columnspan=3, row=4, sticky="nsew")

        self.question = tk.StringVar()
        self.question.set("Question")
        label_question = tk.Label(self.root,textvariable = self.question, bg="black", fg='white', font=("Helvetica", 50))
        label_question.grid(column=1, row=1, columnspan=3, sticky="nsew")

        self.totaltime = tk.StringVar()
        self.totaltime.set("Total Time")
        label_totaltime = tk.Label(self.root,textvariable = self.totaltime, bg="black", fg='white', font=("Helvetica", 50))
        label_totaltime.grid(column=1, row=0, sticky="nsew")

        self.qtime = tk.StringVar()
        self.qtime.set("Question Time")
        self.label_qtime = tk.Label(self.root,textvariable = self.qtime, bg="black", fg='white', font=("Helvetica", 50))
        self.label_qtime.grid(column=3, row=0, sticky="nsew")

        self.a1 = tk.StringVar()
        self.a1.set("a1")
        label_a1 = tk.Label(self.root,textvariable = self.a1, bg="red", fg='white', font=("Helvetica", 50), padx=10)
        label_a1.grid(column=1, row=3, sticky="nsew")

        self.a2 = tk.StringVar()
        self.a2.set("a2")
        label_a2 = tk.Label(self.root,textvariable = self.a2, bg="green", fg='white', font=("Helvetica", 50))
        label_a2.grid(column=1, row=2, sticky="nsew")

        self.a3 = tk.StringVar()
        self.a3.set("a3")
        label_a3 = tk.Label(self.root,textvariable = self.a3, bg="#BA8E23", fg='white', font=("Helvetica", 50))
        label_a3.grid(column=3, row=2, sticky="nsew")

        self.a4 = tk.StringVar()
        self.a4.set("a4")
        label_a4 = tk.Label(self.root,textvariable = self.a4, bg="blue", fg='white', font=("Helvetica", 50))
        label_a4.grid(column=3, row=3, sticky="nsew")

        self.startchar = tk.StringVar()
        self.startchar.set("Press Red to Begin")
        self.label_startchar= tk.Label(self.root,textvariable = self.startchar, bg="black", fg='white', font=("Helvetica", 50))
        self.label_startchar.grid(column=0, row=5, columnspan=5, sticky="nsew")

        self.root.after(1, self.startgame())

        # # Run the main loop
        self.root.mainloop()

    def startgame(self):

        pygame.init()
        self.root.update()
        joysticks = []

        # for al the connected joysticks
        for i in range(0, pygame.joystick.get_count()):
            # create an Joystick object in our list
            joysticks.append(pygame.joystick.Joystick(i))
            # initialize the appended joystick (-1 means last array item)
            joysticks[-1].init()
            # print a statement telling what the name of the controller is
            print ("Detected joystick ")
            print(joysticks[-1].get_name())

        while 1:

            waitpress = True
            while waitpress:
                commands = pygame.event.get()
                if commands:
                    for event in commands:
                        if event.type == 1539:
                            if event.button == 11:
                                waitpress = False

            self.label_startchar.destroy()
            self.root.update()

            commands = pygame.event.get()
            clock = pygame.time.Clock()
            keepPlaying = True

            questionlist = questions()
            questionlist.load_questions()
            score = 0

            startt = time.time()
            while keepPlaying:

                question = questionlist.get_random_question()
                # questionlist.print_question(question)
                qtime = time.time()

                awnser = 0
                while awnser == 0:
                    commands = pygame.event.get()
                    if commands:
                        for event in commands:
                            if event.type == 1539:
                                awnser = questionlist.check_answer(event.button, question)
                    now =  int(100 - (10 * round(time.time() - qtime, 1)))
                    self.update(int(round(60 - (time.time() - startt), 0)), now, score, question)
                    if now < 0:
                        awnser = 2
                        break
                    if startt < time.time() - 60:
                        awnser = 2
                        break
                if awnser == 1:
                    score += now
                else:
                    keepPlaying = False

                self.update(0, 0, score, question)
            
            self.startchar.set("Game Over, Press Red to Begin")
            self.question.set('')
            self.a1.set('')
            self.a2.set('')
            self.a3.set('')
            self.a4.set('')
            self.label_startchar= tk.Label(self.root,textvariable = self.startchar, bg="black", fg='white', font=("Helvetica", 50))
            self.label_startchar.grid(column=0, row=5, columnspan=5, sticky="nsew")
            self.root.update()
                
            # print("Final Score: " + str(score))


    def update(self, ttime, timenscore, score, question):
        self.score.set("Score: " + str(score))
        self.question.set(question['question'])
        self.a1.set(question['options'][0])
        self.a2.set(question['options'][1])
        self.a3.set(question['options'][2])
        self.a4.set(question['options'][3])
        self.totaltime.set(str(ttime))
        self.qtime.set(str(int(timenscore)))
        self.root.update()
        # self.label1 = tk.Label(self.root, text=str(score))
        # self.label2 = tk.Label(self.root, text=str(timenscore))
        # label = tk.Label(self.root, text="Welcome to the GUI!")
        # label = tk.Label(self.root, text="Welcome to the GUI!")
        return

if __name__ == "__main__":
    gamegui = gui().instance()