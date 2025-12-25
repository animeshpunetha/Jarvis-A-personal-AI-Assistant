import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import memory_manager
import datetime
import psutil
import requests
from google import genai
from google.genai import types
import os
import pyperclip
import screen_brightness_control as sbc
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL, GUID, CoCreateInstance
from pycaw.pycaw import IAudioEndpointVolume, IMMDeviceEnumerator

# CLSID_MMDeviceEnumerator is a GUID that represents the class identifier for the MMDeviceEnumerator COM object
CLSID_MMDeviceEnumerator = GUID("{BCDE0395-E52F-467C-8E3D-C4579291692E}")


client = genai.Client(api_key="AIzaSyCOz_CroRcJtaB8ObiVUXRa1CG-czwCrHA")

recognizer = sr.Recognizer()


def processCommand(command):
    print("You said: ", command)
    print("Jarvis is processing your command...")

    if("open google" in command.lower()):
        webbrowser.open("https://www.google.com")
    elif("open youtube" in command.lower()):
        webbrowser.open("https://www.youtube.com")
    elif("open whatsapp" in command.lower()):
        webbrowser.open("https://www.whatsapp.com")
    elif("open chat gpt" in command.lower()):
        webbrowser.open("https://chat.openai.com")
    elif("open github" in command.lower()):
        webbrowser.open("https://github.com")
    elif("open gemini" in command.lower()):
        webbrowser.open("https://gemini.google.com/app")
    elif("open linkedin" in command.lower()):
        webbrowser.open("https://linkedin.com")
    elif("open instagram" in command.lower()):
        webbrowser.open("https://instagram.com")
    elif command.lower().startswith("play"):
        parts = command.lower().split(" ")
        if len(parts) > 1:
            song = " ".join(parts[1:])
            if song in musicLibrary.music:
                link = musicLibrary.music[song]
                webbrowser.open(link)
            else:
                speak(f"I could not find {song} in the library")
        else:
            speak("Please specify a song to play")

    elif command.lower().startswith("status report"):
        # Time
        now = datetime.datetime.now()
        time_str = now.strftime("%H:%M")
        
        # Battery
        battery = psutil.sensors_battery()
        percent = battery.percent
        charging = "charging" if battery.power_plugged else "not charging"

        report = f"Current time is {time_str}. Battery is at {percent} percent and {charging}."
        speak(report)

    # Volume & Brightness Control:
    
    elif "brightness" in command:
        # Expected: "brightness 50"
        import re
        nums = re.findall(r'\d+', command)
        if nums:
            level = int(nums[0])
            sbc.set_brightness(level) # Direct Python control
            speak(f"Brightness set to {level} percent")
        else:
            speak("Please specify a brightness level.")

    elif "volume" in command:
        # Expected: "volume 50"
        import re
        nums = re.findall(r'\d+', command)
        if nums:
            vol_req = int(nums[0])
            
            # Setup Volume Control using direct COM (bypassing broken pycaw wrappers)
            try:
                enumerator = CoCreateInstance(
                    CLSID_MMDeviceEnumerator,
                    IMMDeviceEnumerator,
                    CLSCTX_ALL
                )
                # EDataFlow.eRender = 0, ERole.eMultimedia = 1
                device = enumerator.GetDefaultAudioEndpoint(0, 1)
                interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                
                # Set volume
                scalar_volume = vol_req / 100.0
                volume.SetMasterVolumeLevelScalar(scalar_volume, None)
                speak(f"Volume set to {vol_req} percent")
            except Exception as e:
                print(f"Volume Error: {e}")
                speak("Sorry, I encountered an error setting the volume.")
        else:
             speak("Please specify a volume level.")

    # Clipboard Summarizer feature
    elif "summarise" in command.lower() or "summarize" in command.lower():
        print("DEBUG: Summarise block executed")
        # Get clipboard content
        text = pyperclip.paste()

        # 2. Safety check: Is there actually text?
        if not text or len(text.strip()) == 0:
            speak("DEBUG: Clipboard is empty.")
            return

        speak("Reading clipboard content... Summarizing...")
        
        # Summarize using Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction="You are a personal assistant. Your name is Jarvis. You are helpful, kind, and honest. Place is India"),
            contents=f"Summarize this text in atmost 100 words: {text}"
        )
        
        # Copy summary to clipboard
        pyperclip.copy(response.text)
        speak("Summary copied to clipboard")

    # Memory Feature
    elif "remember that" in command.lower():
        try:
            # Command: "Jarvis, remember that my phone number is 12345"
            # We want to extract: "my phone number is 12345" as the fact/answer? 
            # Or maybe split by "remember that"?
            
            # Let's try to be smart.
            # "remember that X is Y" -> Question: "What is X?", Answer: "X is Y"
            # But for now, let's just store the raw statement or try to parse a bit.
            
            # Simple approach: Store the whole phrase after "remember that" as the answer,
            # and ask the user what the question should be? No, that's too interactive.
            
            # Better approach for "remember that":
            # User: "Remember that the meeting is at 5 PM"
            # We store: Question="what did i tell you to remember about the meeting?" -> Answer="The meeting is at 5 PM"
            # This is hard to query naturalistically.
            
            # Let's try a key-value approach if possible, or just simple text storage.
            # "Remember that my key is under the mat"
            # Q: "Where is my key?" -> A: "Under the mat"
            # This requires NLP.
            
            # Let's stick to the plan: "extract question and answer".
            # Maybe the user has to say: "Remember: Question? Answer."
            # Or "Remember that [fact]".
            
            # Let's implement a simple "Remember that" -> stores the fact.
            # And when user asks "What do you remember about [topic]?", we search?
            # The plan said: "get_answer(question)".
            
            # Let's support: "Remember that [fact]"
            # And we index it by the whole sentence? No.
            
            # Let's try to support: "Remember [Question] is [Answer]"
            # "Remember my password is 1234" -> Q: "my password", A: "1234"
            
            # Simplest robust way for v1:
            # "Remember that [fact]" -> Save fact.
            # But how to retrieve?
            
            # Let's look at the implementation plan again.
            # "Check if the command matches a known question in memory."
            
            # Let's assume the user asks a question directly.
            # So we need to store it as a question.
            
            # Let's change the input format slightly to be explicit for now, or use simple splitting.
            # "Remember that [X] is [Y]"
            parts = command.lower().split("remember that")
            if len(parts) > 1:
                fact = parts[1].strip()
                # Try to split by "is"
                if " is " in fact:
                    q, a = fact.split(" is ", 1)
                    q = "what is " + q.strip()
                    a = fact.strip() # Store the whole fact as the answer
                    memory_manager.add_memory(q, a)
                    speak(f"I'll remember that {fact}")
                else:
                    # Fallback: just store the fact with a generic question?
                    # Or maybe the user just wants to store a note.
                    # Let's store it as "what did i say about [fact]"? No.
                    # Let's just say we couldn't parse it for now.
                    speak("I can only remember facts in the format: 'Remember that X is Y'")
            
        except Exception as e:
            print(f"Memory Error: {e}")
            speak("I couldn't save that memory.")

    # Check Memory for Questions
    elif (answer := memory_manager.get_answer(command.lower())):
        speak(answer)

    # Response through Gemini AI flash model 2.5
    else :
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction="You are a personal assistant. Your name is Jarvis. You are helpful, kind, and honest. Place is India"),
            contents=command
        )
        speak(response.text)
        

    pass

# def speak(text):
#     print(f"DEBUG: Speaking '{text}'")
#     engine = pyttsx3.init()
#     try:
#         engine.say(text)
#         engine.runAndWait()
#     except Exception as e:
#         print(f"DEBUG: Error in speak: {e}")

def speak(text):
    print(f"DEBUG: Speaking '{text}'")
    engine = pyttsx3.init()
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"DEBUG: Error in speak: {e}")

if __name__ == "__main__":
    try:
        speak("Initializing Jarvis...") 
        while True:
            #listen for the wake word Jarvis
            #obtain audio from the microphone
            r = sr.Recognizer()
            
            print("recognising...")

            #recognise speech using Google Web Speech API
            try:
                with sr.Microphone() as source:
                    # recognizer.adjust_for_ambient_noise(source)
                    print("Listening...")
                    audio = r.listen(source)
                wake_word = r.recognize_google(audio)
                print(f"You said the wake word: {wake_word}")

                if(wake_word.lower() == "jarvis"):
                    speak("Hello! How can I help you?")
                    #listen for command

                    with sr.Microphone() as source:
                        print("Jarvis active...")
                        audio = r.listen(source)
                        command = r.recognize_google(audio)

                        processCommand(command)
                        
        
            except sr.UnknownValueError:
                print("Could not understand audio")         
            except sr.RequestError as e:
                print(f"Google Web Speech API error; {e}") 
    except KeyboardInterrupt:
        print("\nExiting Jarvis...")
    except Exception as e:
        print(f"An error occurred: {e}") 
        

