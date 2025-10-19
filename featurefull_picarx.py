from pydoc import text
from vilib import Vilib
from picarx import Picarx
from robot_hat import Music, TTS
from time import sleep, time, strftime, localtime
import threading
import readchar
import os

print("Testing imports")

class FeatureFullPicarx(Picarx):

    TTS_MANUAL = '''
    Input key to call the function!
        space: Play sound effect (Car horn)
        c: Play sound effect with threads
        t: Text to speak
        q: Play/Stop Music
    '''

    KEYBOARD_MANUAL = '''
    Press self.keys on self.keyboard to control PiCar-X!
        w: Forward
        a: Turn left
        s: Backward
        d: Turn right
        i: Head up
        k: Head down
        j: Turn head left
        l: Turn head right
        ctrl+c: Press to exit 
    '''

    DISPLAY_MANUAL = '''
    Input self.key to call the function!
        q: Take photo
        1: Color detect : red
        2: Color detect : orange
        3: Color detect : yellow
        4: Color detect : green
        5: Color detect : blue
        6: Color detect : purple
        0: Switch off Color detect
        r: Scan the QR code
        f: Switch ON/OFF face detect
        s: Display detected object information
    '''


    def __init__(self):
        self.key = readchar.readkey()
        self.key = self.key.lower()
        self.tts = TTS()

        self.flag_bgm = False
        self.flag_face = False
        self.flag_color = False
        self.qr_code_flag = False
        print("Testing Init")

    """
    @staticmethod
    def show_info(manual: str):
        print("\033[H\033[J",end='')  # clear terminal windows
        print(manual)

    @staticmethod
    def show_all_manuals():
        print(TTS_MANUAL, KEYBOARD_MANUAL, DISPLAY_MANUAL)

    def face_detect(self, flag):
        print("Face Detect:" + str(flag))
        Vilib.face_detect_switch(flag)


    def qrcode_detect(self):
        global qr_code_flag
        if qr_code_flag == True:
            Vilib.qrcode_detect_switch(True)
            print("Waitting for QR code")

        text = None
        while True:
            temp = Vilib.detect_obj_parameter['qr_data']
            if temp != "None" and temp != text:
                text = temp
                print('QR code:%s'%text)
            if qr_code_flag == False:
                break
            sleep(0.5)
        Vilib.qrcode_detect_switch(False)


    def take_photo(self):
        _time = strftime('%Y-%m-%d-%H-%M-%S',localtime(time()))
        name = 'photo_%s'%_time
        username = os.getlogin()

        path = f"/home/{username}/Pictures/"
        Vilib.take_photo(name, path)
        print('photo save as %s%s.jpg'%(path,name))


    def object_show(self):
        global flag_color, flag_face

        if flag_color is True:
            if Vilib.detect_obj_parameter['color_n'] == 0:
                print('Color Detect: None')
            else:
                color_coodinate = (Vilib.detect_obj_parameter['color_x'],Vilib.detect_obj_parameter['color_y'])
                color_size = (Vilib.detect_obj_parameter['color_w'],Vilib.detect_obj_parameter['color_h'])
                print("[Color Detect] ","Coordinate:",color_coodinate,"Size",color_size)

        if flag_face is True:
            if Vilib.detect_obj_parameter['human_n'] == 0:
                print('Face Detect: None')
            else:
                human_coodinate = (Vilib.detect_obj_parameter['human_x'],Vilib.detect_obj_parameter['human_y'])
                human_size = (Vilib.detect_obj_parameter['human_w'],Vilib.detect_obj_parameter['human_h'])

    def detect_cliff(self):
        "Cliff Detection"
        try:
            while True:
                gm_val_list = self.get_grayscale_data()
                gm_state = self.get_cliff_status(gm_val_list)
                # print("cliff status is:  %s"%gm_state)

                if gm_state is False:
                    state = "safe"
                    self.stop()
                else:
                    state = "danger"   
                    self.backward(80)
                    if last_state == "safe":
                        tts.say("danger")
                        sleep(0.1)
                last_state = state
        except KeyboardInterrupt:
            self.stop()
            sleep(0.1)

        finally:
            self.stop()
            print("stop and exit")
            sleep(0.1)

        
    def keyboard_control(self):
        FeatureFullPicarx.show_info(KEYBOARD_MANUAL)
        while True:
            if self.key in('wsadikjl'): 
                if 'w' == self.key:
                    self.set_dir_servo_angle(0)
                    self.forward(80)
                elif 's' == self.key:
                    self.set_dir_servo_angle(0)
                    self.backward(80)
                elif 'a' == self.key:
                    self.set_dir_servo_angle(-30)
                    self.forward(80)
                elif 'd' == self.key:
                    self.set_dir_servo_angle(30)
                    self.forward(80)
                elif 'i' == self.key:
                    tilt_angle+=5
                    if tilt_angle>30:
                        tilt_angle=30
                elif 'k' == self.key:
                    tilt_angle-=5
                    if tilt_angle<-30:
                        tilt_angle=-30
                elif 'l' == self.key:
                    pan_angle+=5
                    if pan_angle>30:
                        pan_angle=30
                elif 'j' == self.key:
                    pan_angle-=5
                    if pan_angle<-30:
                        pan_angle=-30                 

                self.set_cam_tilt_angle(tilt_angle)
                self.set_cam_pan_angle(pan_angle)      
                sleep(0.5)
                self.forward(0)
          
            elif self.key == readchar.self.key.CTRL_C:
                print("\n Quit")
                break

    def sounds(self, path=None, words=None | str):
        FeatureFullPicarx.show_info(TTS_MANUAL)
        while True:
            if self.key == "q":
                self.flag_bgm = not self.flag_bgm
                if self.flag_bgm is True:
                    print('Play Music')
                    music.music_play(path if path else '../musics/slow-trail-Ahjay_Stelino.mp3')
                else:
                    print('Stop Music')
                    music.music_stop()

            elif self.key == readchar.self.key.SPACE:
                print('Beep beep beep !')
                music.sound_play(path if path else '../sounds/car-double-horn.wav')
                sleep(0.05)

            elif self.key == "c":
                print('Beep beep beep !')
                music.sound_play_threading(path if path else '../sounds/car-double-horn.wav')
                sleep(0.05)

            elif self.key == "t":
                words = "Hello"
                self.tts.say(words)

    def say(self, words: str):
        if words.strip():
            self.tts.say(words)
    """

if __name__ == "__main__":
    fpx = FeatureFullPicarx()
    print("Testing Object Init")
    fpx.forward(10)
    sleep(1)
    fpx.stop()
    
