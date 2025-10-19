from picarx import Picarx
from general_picarx import GeneralPicarx, safety, stop_all_functions
from robot_hat import TTS
import readchar
import time
import os
from groq import Groq
import subprocess
import signal  # Added missing import
import joblib

class EnhancedPicarx(GeneralPicarx):
    
    
    def record_audio(self):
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
        
        except Exception as e:
            print(f"{e} an error has occured.")

    def chat(self):
        try:

            client = Groq(
                api_key='os.getenv(GROQ_API_KEY)'
                #api_key=os.environ.get("GROQ_API_KEY")
            )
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

            filename = os.path.dirname(__file__) + "/hello.wav" # Replace with your audio file!

            # Open the audio file
            with open(filename, "rb") as file:
                # Create a transcription of the audio file
                transcription = client.audio.transcriptions.create(
                file=file, # Required audio file
                model="whisper-large-v3-turbo", # Required model to use for transcription
                prompt="Specify context or spelling",  # Optional
                response_format="verbose_json",  # Optional
                timestamp_granularities = ["word", "segment"], # Optional (must set response_format to "json" to use and can specify "word", "segment" (default), or both)
                language="en",  # Optional
                temperature=0.0  # Optional
                )
                # To print only the transcription text, you'd use print(transcription.text) (here we're printing the entire transcription object to access timestamps)
                #print(transcription.text)

            model = joblib.load("intent_classifier_sgd.pkl")
            pred = model.predict([transcription.text])[0]
            print(model)
            if pred == 'none':
                chat_completion = client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an intelligent robot within the Picar-x Sunfounder robot in a Raspberry Pi 5. You will help users with their everyday life."
                                        "Keep your responses terse; around one sentence."
                        },
                        {
                            "role": "user",
                            "content": f"{transcription.text}",
                        }
                    ],
                    model="llama-3.3-70b-versatile",
                )
                # Return the assistant's reply
                return chat_completion.choices[0].message.content

            return pred

        except KeyboardInterrupt as e:
            print(f"{e} keyboard interrupt. quitting...")
            os.killpg(os.getpgid(process.pid), signal.SIGINT)
        

