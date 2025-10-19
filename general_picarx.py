from picarx import Picarx
from robot_hat import TTS, Music
import os
import threading
import time
from vilib import Vilib
import readchar

def safety(obj):
    SafeDistance = 40   # > 40 safe. keep going
    DangerDistance = 20 # > 20 danger. stop
    ultrasonic_danger_sig = obj.ultrasonic.read() <= DangerDistance
    obj.set_cliff_reference([200, 200, 200])
    gm_val_list = obj.get_grayscale_data()
    gm_state = obj.get_cliff_status(gm_val_list)
    # Only stop if danger detected by cliff or ultrasonic
    if gm_state is not False or ultrasonic_danger_sig:
        obj.stop()

def stop_all_functions(func):
    def wrapper(self, *args, **kwargs):
        # Start safety thread
        def run_safety():
            while getattr(threading.current_thread(), "running", True):
                safety(self)
                time.sleep(0.05)

        safety_thread = threading.Thread(target=run_safety)
        safety_thread.running = True
        safety_thread.start()

        try:
            return func(self, *args, **kwargs)
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Stopping all functions and resetting the car.")
        finally:
            # Stop safety thread
            safety_thread.running = False
            safety_thread.join()

            # Final cleanup
            self.set_cliff_reference([200, 200, 200])
            self.set_motor_speed(1, 0)
            self.set_motor_speed(2, 0)
            self.set_dir_servo_angle(0)
            self.set_cam_tilt_angle(0)
            self.set_cam_pan_angle(0)
            self.stop()
    return wrapper

class GeneralPicarx(Picarx):   
    def __init__(self):
        if os.getuid() != 0:
            print(f"\033[0;33m{'The program needs to be run using sudo, otherwise there may be no sound.'}\033[0m")
        super().__init__()
        self.set_dir_servo_angle(0)  # set direction servo to 0 degree
        self.set_cam_tilt_angle(0)    # set camera tilt servo to 0 degree
        self.set_cam_pan_angle(0)     # set camera pan servo to 0 degree
        self.set_motor_speed(1, 0)    # set motor 1 speed
        self.set_motor_speed(2, 0)    # set motor 2 speed
        self.dir_current_angle = 0     # current direction angle
        self.DIR_MAX = 30              # max direction angle 
    """    
    @stop_all_functions
    def forward(self, speed = 40):
        super().forward()
    
    @stop_all_functions
    def backward(self, speed = 40):
        super().backward()

    @stop_all_functions
    def left(self):
        self.set_dir_servo_angle(30)
        self.forward(40)

    @stop_all_functions
    def right(self):
        self.set_dir_servo_angle(-30)
        self.forward(40)
    """
    @stop_all_functions
    def keyboard_control(self):
        try:
            gm_val_list = self.get_grayscale_data()
            gm_state = self.get_cliff_status(gm_val_list)
            last_state = "safe"
            tts = TTS()
            if gm_state is False:
                state = "safe"
                self.stop()
            else:
                state = "danger"   
                self.backward(80)
                if last_state == "safe":
                    tts.say("danger")
                    time.sleep(0.1)
            last_state = state
            manual = '''
                    Press keys on keyboard to control PiCar-X!
                    w: Forward
                    a: Turn left
                    s: Backward
                    d: Turn right
                    i: Head up
                    k: Head down
                    j: Turn head left
                    l: Turn head right
                    ctrl+c: Press twice to exit the program
                '''
            print("\033[H\033[J",end='')  # clear terminal windows
            print(manual)

            pan_angle = 0
            tilt_angle = 0
            while True:
                key = readchar.readkey()
                key = key.lower()
                if key in('wsadikjl'): 
                    if 'w' == key:
                        self.set_dir_servo_angle(0)
                        self.forward(80)
                        
                    elif 's' == key:
                        self.set_dir_servo_angle(0)
                        self.backward(80)
                    elif 'a' == key:
                        self.set_dir_servo_angle(-30)
                        self.forward(80)
                    elif 'd' == key:
                        self.set_dir_servo_angle(30)
                        self.forward(80)
                    elif 'i' == key:
                        tilt_angle+=5
                        if tilt_angle>30:
                            tilt_angle=30
                    elif 'k' == key:
                        tilt_angle-=5
                        if tilt_angle<-30:
                            tilt_angle=-30
                    elif 'l' == key:
                        pan_angle+=5
                        if pan_angle>30:
                            pan_angle=30
                    elif 'j' == key:
                        pan_angle-=5
                        if pan_angle<-30:
                            pan_angle=-30                 

                    self.set_cam_tilt_angle(tilt_angle)
                    self.set_cam_pan_angle(pan_angle)      
                    time.sleep(0.5)
                    self.forward(0)
            
                elif key == readchar.key.CTRL_C:
                    print("\n Quit")
                    return

        finally:
            self.stop_all_functions()

    @stop_all_functions
    def example_tts(self, text: str):
        try:
            if os.geteuid() != 0:
                print(f"\033[0;33m{'The program needs to be run using sudo, otherwise there may be no sound.'}\033[0m")

            music = Music()
            tts = TTS()

            manual = '''
            Input key to call the function!
                space: Play sound effect (Car horn)
                c: Play sound effect with threads
                t: Text to speak
                q: Play/Stop Music
            '''
            print(manual)

            flag_bgm = False
            music.music_set_volume(20)
            tts.lang("en-US")

            while True:
                key = readchar.readkey()
                key = key.lower()
                if key == "q":
                    flag_bgm = not flag_bgm
                    if flag_bgm is True:
                        print('Play Music')
                        music.music_play('../musics/slow-trail-Ahjay_Stelino.mp3')
                    else:
                        print('Stop Music')
                        music.music_stop()

                elif key == readchar.key.SPACE:
                    print('Beep beep beep !')
                    music.sound_play('../sounds/car-double-horn.wav')
                    time.sleep(0.05)

                elif key == "c":
                    print('Beep beep beep !')
                    music.sound_play_threading('../sounds/car-double-horn.wav')
                    time.sleep(0.05)

                elif key == "t":
                    words = text
                    print(f'{words}')
                    tts.say(words)
        
        except Exception as e:
            print(f"{e} an error has occured")

    @stop_all_functions         
    def face_tracking(self):
        def clamp_number(num,a,b):
            return max(min(num, max(a, b)), min(a, b))
    
        Vilib.camera_start()
        Vilib.display()
        Vilib.face_detect_switch(True)
        x_angle =0
        y_angle =0
        while True:
            if Vilib.detect_obj_parameter['human_n']!=0:
                coordinate_x = Vilib.detect_obj_parameter['human_x']
                coordinate_y = Vilib.detect_obj_parameter['human_y']
                
                # change the pan-tilt angle for track the object
                x_angle +=(coordinate_x*10/640)-5
                x_angle = clamp_number(x_angle,-35,35)
                self.set_cam_pan_angle(x_angle)

                y_angle -=(coordinate_y*10/480)-5
                y_angle = clamp_number(y_angle,-35,35)
                self.set_cam_tilt_angle(y_angle)

                time.sleep(0.05)

            else:
                pass
                time.sleep(0.05)

    @stop_all_functions
    def color_tracking(self):
        def clamp_number(num,a,b):
            return max(min(num, max(a, b)), min(a, b))
        Vilib.camera_start()
        Vilib.display()
        Vilib.color_detect("red")
        speed = 50
        dir_angle=0
        x_angle =0
        y_angle =0
        while True:
            if Vilib.detect_obj_parameter['color_n']!=0:
                coordinate_x = Vilib.detect_obj_parameter['color_x']
                coordinate_y = Vilib.detect_obj_parameter['color_y']
                
                # change the pan-tilt angle for track the object
                x_angle +=(coordinate_x*10/640)-5
                x_angle = clamp_number(x_angle,-35,35)
                self.set_cam_pan_angle(x_angle)

                y_angle -=(coordinate_y*10/480)-5
                y_angle = clamp_number(y_angle,-35,35)
                self.set_cam_tilt_angle(y_angle)

                # move
                # The movement direction will change slower than the pan/tilt direction 
                # change to avoid confusion when the picture changes at high speed.
                if dir_angle > x_angle:
                    dir_angle -= 1
                elif dir_angle < x_angle:
                    dir_angle += 1
                self.set_dir_servo_angle(x_angle)
                self.forward(speed)
                time.sleep(0.05)

            else :
                self.forward(0)
                time.sleep(0.05)






