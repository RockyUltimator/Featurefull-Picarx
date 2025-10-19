from enhanced_picarx import EnhancedPicarx, safety, stop_all_functions
from robot_hat import TTS
import joblib
import time
import os
"""
def record_voice():
    try:

        command = [
            "arecord",
            "-D", "plughw:3,0",  # <- Use your actual card/device numbers here
            "-f", "cd",          # Format: CD-quality (16-bit 44.1kHz stereo)
            "hello.wav",
        ]

        # Start arecord in its own process group
        process = subprocess.Popen(command, preexec_fn=os.setsid)

        time.sleep(5)  # Record for 5 seconds

        # Send Ctrl+C (SIGINT) to the whole process group
        os.killpg(os.getpgid(process.pid), signal.SIGINT)

        transcription_command = [
            "vosk-transcriber", "-i ",
            "test.mp4", "-o", "test.txt", 
            "-m", "models/vosk-model-en-us-0.22"
        ]

        process = subprocess.Popen(transcription_command, preexec_fn=os.setsid)

        process.wait()

        with open("transcription.txt", 'r') as file:
            transcription = file.read()
            return transcription
        
    except FileNotFoundError as e:
        print(f"{e} File not found error at record_voice")
    
    except Exception as e:
        print(f"{e} An error has occured in record_voice")


def chat_with_ai(prompt: str):
    try:
        # Set up the Gemini API key
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])

        # Initialize chat model
        chat = genai.GenerativeModel("models/gemini-1.5-flash").start_chat(
            history=[],
            context="You are an intelligent robot within the Picar-x Sunfounder robot in a Raspberry Pi 5. You will help users with their everyday life."
        )

        # Send a message
        response = chat.send_message(prompt)

        return response.text

    except Exception as e:
        print(f"An error occurred in chat_with_ai: {e}")
        return None

def list_python_files_sorted(directory):
    # Get all .py files in the directory
    python_files = [f for f in os.listdir(directory) if f.endswith(".py")]
    
    # Sort the list alphabetically
    python_files.sort()
    
    # Create a dictionary with order as the key
    return {i + 1: filename for i, filename in enumerate(python_files)}

# Example usage

"""
tts = TTS()
def main():
    try:
        px = EnhancedPicarx()
        while True:
            tts = TTS()
            instructions = """
            1: keyboard control
            2: example tts
            3: face tracking
            4: color tracking
            5: record audio (don't use this yet!)
            6: chat
            \n
            """
            print(instructions)

            user_selection = int(input("Enter your choice:"))
            match user_selection:
                case 0:
                    break
                case 1:
                    px.keyboard_control()
                
                case 2:
                    px.example_tts()
                
                case 3:
                    px.face_tracking()
                
                case 4:
                    px.color_tracking()
                    
                case 5:
                    px.record_audio()
                
                case 6:
                    response = px.chat()
                    if response == 'move_forward':
                        px.forward(40)
                        time.sleep(3)
                        px.stop()
                    elif response == 'move_backward':
                        px.backward(40)
                        time.sleep(3)
                        px.stop()

                    elif response == 'turn_left':
                        px.set_dir_servo_angle(-30)
                        px.forward(40)
                        time.sleep(3)
                        px.stop()

                    elif response == 'turn_right':
                        px.set_dir_servo_angle(30)
                        px.forward(40)
                        time.sleep(3)
                        px.stop()
                        
                    else:
                        print(response)
                        return response
        
    except Exception as e:
        print(f"{e} an error has occured")
    
    finally:
        print("by by")
if __name__ == "__main__":
    tts.say("Testing")
    try:
        while True:
            response = main()
            if response:
                tts.say(response)
    
    except KeyboardInterrupt as e:
        print(f"{e} keyboard interrupt. quitting")
