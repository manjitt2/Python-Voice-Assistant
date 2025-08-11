# main.py

import speech_recognition as sr
import pyttsx3
import json
import os

# --- CORE COMPONENTS INITIALIZATION ---

# Initialize the speech recognizer
recognizer = sr.Recognizer()

# Initialize the text-to-speech (TTS) engine
tts_engine = pyttsx3.init()

# Define the filename for storing tasks
TASKS_FILE = "tasks.json"

# --- HELPER FUNCTIONS FOR TASK MANAGEMENT ---

def save_tasks(tasks):
    """Saves the list of tasks to a JSON file."""
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f)

def load_tasks():
    """Loads tasks from the JSON file. Returns an empty list if the file doesn't exist."""
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, 'r') as f:
        return json.load(f)

# --- VOICE I/O FUNCTIONS ---

def speak(text):
    """Converts text to speech and prints it to the console."""
    print(f"Assistant: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()

def listen_for_command():
    """Listens for a voice command from the microphone and returns it as text."""
    with sr.Microphone() as source:
        print("\nListening for a command...")
        # Adjust for ambient noise to improve recognition accuracy
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

        try:
            # Use Google's speech recognition to convert audio to text
            command = recognizer.recognize_google(audio)
            print(f"You said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            speak("Sorry, I did not understand that. Please try again.")
            return None
        except sr.RequestError:
            # This happens if there's an issue with the API (e.g., no internet)
            speak("Sorry, I'm having trouble connecting to my speech service.")
            return None

# --- MAIN APPLICATION LOGIC ---

def main():
    """The main function to run the task manager application."""
    tasks = load_tasks()
    speak("Hello! I am your voice-activated task manager. How can I help you?")

    while True:
        command = listen_for_command()

        if command is None:
            continue

        # Command to add a task
        if "add the task" in command or "add a task" in command:
            speak("What is the task?")
            task_description = listen_for_command()
            if task_description:
                tasks.append(task_description)
                save_tasks(tasks)
                speak(f"Okay, I've added the task: {task_description}")

        # Command to list all tasks
        elif "list the tasks" in command or "show my tasks" in command:
            if not tasks:
                speak("You have no tasks in your list.")
            else:
                speak("Here are your current tasks:")
                for i, task in enumerate(tasks):
                    speak(f"Task {i + 1}: {task}")

        # Command to remove a task
        elif "remove the task" in command or "delete the task" in command:
            if not tasks:
                speak("You have no tasks to remove.")
                continue

            speak("Which task number would you like to remove?")
            # We list them so the user knows the number
            for i, task in enumerate(tasks):
                speak(f"Task {i + 1}: {task}")
            
            response = listen_for_command()
            # Check if the user said a number
            if response and any(char.isdigit() for char in response):
                # A simple way to extract a number from spoken words like "task number two"
                try:
                    task_number_str = ''.join(filter(str.isdigit, response))
                    task_number = int(task_number_str)
                    if 1 <= task_number <= len(tasks):
                        removed_task = tasks.pop(task_number - 1)
                        save_tasks(tasks)
                        speak(f"I have removed the task: {removed_task}")
                    else:
                        speak("Sorry, that's not a valid task number.")
                except ValueError:
                    speak("Sorry, I didn't catch a valid number.")
            # A simple way to try to find the task by name if number fails
            elif response:
                found = False
                for task in tasks:
                    if response in task:
                        tasks.remove(task)
                        save_tasks(tasks)
                        speak(f"Okay, I found and removed the task: {task}")
                        found = True
                        break
                if not found:
                    speak("I couldn't find a task with that name or number.")

        # Command to exit the application
        elif "exit" in command or "goodbye" in command or "stop" in command:
            speak("Goodbye! Saving your tasks.")
            break
        
        else:
            speak("Sorry, I don't recognize that command.")

if __name__ == "__main__":
    main()