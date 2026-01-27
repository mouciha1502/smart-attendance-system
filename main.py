from kivymd.app import MDApp
from kivy.lang import Builder
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from datetime import datetime
from datetime import date
from plyer import gps
from kivymd.toast import toast
import math
import cv2
import time
import threading
KV = '''
Screen:
    MDBoxLayout:
        orientation: "vertical"
        padding: "20dp"
        spacing: "22dp"

        MDCard:
            radius: [26]
            elevation: 10
            md_bg_color: app.theme_cls.primary_color
            size_hint_y: None
            height: "140dp"

            MDBoxLayout:
                orientation: "vertical"
                padding: "22dp"
                spacing: "6dp"

                MDLabel:
                    text: "Welcome, Staff"
                    font_style: "H5"
                    bold: True
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 1,1,1,1

                MDLabel:
                    id: date_time
                    halign: "center"
                    theme_text_color: "Custom"
                    text_color: 1,1,1,0.85

        MDGridLayout:
            cols: 2
            spacing: "16dp"
            size_hint_y: None
            height: "130dp"

            MDCard:
                radius: [22]
                elevation: 8
                MDBoxLayout:
                    orientation: "vertical"
                    padding: "18dp"
                    spacing: "6dp"
                    MDLabel:
                        text: "Location"
                        theme_text_color: "Hint"
                    MDLabel:
                        id: gps_status
                        text: "Fetching GPS..."
                        bold: True


            MDCard:
                radius: [22]
                elevation: 8
                MDBoxLayout:
                    orientation: "vertical"
                    padding: "18dp"
                    spacing: "6dp"
                    MDLabel:
                        text: "Status"
                        theme_text_color: "Hint"
                    MDLabel:
                        id: status_text
                        text: "Waiting for action"
                        bold: True

        MDCard:
            radius: [26]
            elevation: 10
            MDBoxLayout:
                orientation: "vertical"
                padding: "24dp"
                spacing: "12dp"
                MDLabel:
                    id: camera_text
                    text: "Camera idle"
                    halign: "center"
                    theme_text_color: "Hint"

        MDGridLayout:
            cols: 2
            spacing: "20dp"
            size_hint_y: None
            height: "170dp"

            MDCard:
                radius: [30]
                elevation: 12
                md_bg_color: 0.15, 0.6, 1, 1
                on_release: app.mark_in()
                MDLabel:
                    text: "MARK IN"
                    halign: "center"
                    bold: True
                    theme_text_color: "Custom"
                    text_color: 1,1,1,1

            MDCard:
                radius: [30]
                elevation: 12
                md_bg_color: 1, 0.35, 0.35, 1
                on_release: app.mark_out()
                MDLabel:
                    text: "MARK OUT"
                    halign: "center"
                    bold: True
                    theme_text_color: "Custom"
                    text_color: 1,1,1,1
'''
class AttendanceApp(MDApp):
    def start_gps(self):
        try:
            gps.configure(on_location=self.on_location)
            gps.start(minTime=1000, minDistance=1)
        except NotImplementedError:
            print("GPS not supported on this device")
    def stop_gps(self):
        try:
            gps.stop()
        except:
            pass
    # ===== COLLEGE LOCATION =====
    COLLEGE_LAT = 11.012345
    COLLEGE_LON = 76.987654
    RADIUS_METERS = 200
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "DeepPurple"
        self.in_done = False
        screen = Builder.load_string(KV)
        screen.ids.date_time.text = datetime.now().strftime("%d %b %Y • %I:%M %p")
        self.start_gps()
        from datetime import date
        self.today = date.today()
        self.in_done = False
        self.out_done = False
        self.in_time = None
        self.out_time = None
        return screen
    from datetime import date
    def check_new_day(self):
        if date.today() != self.today:
        # New day detected → reset everything
            self.today = date.today()
            self.in_done = False
            self.out_done = False
            self.in_time = None
            self.out_time = None

            self.root.ids.status_text.text = "New day started. Please mark IN"
            self.root.ids.camera_text.text = "Camera idle"

    def on_location(self, **kwargs):
        self.current_lat = kwargs.get('lat')
        self.current_lon = kwargs.get('lon')
    # UI update
        self.root.ids.gps_status.text = (
            f"Lat: {round(self.current_lat, 5)}\n"
            f"Lon: {round(self.current_lon, 5)}"
        )
    # ===== GPS DISTANCE =====
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        R = 6371000
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = math.sin(dphi/2)**2 + \
            math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    def is_inside_college(self):
    # REAL GPS irundhaa adha use pannum
        if hasattr(self, "current_lat") and hasattr(self, "current_lon"):
            lat = self.current_lat
            lon = self.current_lon
        else:
        # DEMO fallback (PC / laptop)
            lat = 11.012300
            lon = 76.987600
        distance = self.calculate_distance(
            lat, lon,
            self.COLLEGE_LAT, self.COLLEGE_LON
        )
    # 🔥 UI update HERE (idhu dhaan missing)
        if distance <= self.RADIUS_METERS:
            self.root.ids.gps_status.text = "Inside College ✅"
            return True
        else:
            self.root.ids.gps_status.text = "Outside College ❌"
            return False
    # ===== CAMERA =====
    def open_camera(self):
        face_cascade = cv2.CascadeClassifier(
            "haarcascade_frontalface_default.xml"
        )
        cap = cv2.VideoCapture(0)
        start = time.time()
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y),
                              (x+w, y+h), (0, 255, 0), 2)
            cv2.imshow("Face Verification", frame)
            if time.time() - start > 5:
                break
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            if face_cascade.empty():
                print("❌ Face cascade not loaded")
            return

        cap.release()
        cv2.destroyAllWindows()
    def start_gps(self):
        try:
            gps.configure(on_location=self.on_location)
            gps.start(minTime=1000, minDistance=1)
        except NotImplementedError:
            print("GPS not supported on this device")
    # ===== MARK IN =====
    def mark_in(self):
        self.check_new_day()

        if self.in_done:
            self.root.ids.status_text.text = "❌ Already marked IN"
            return
        if not self.is_inside_college():
            self.root.ids.status_text.text = "❌ Not inside college campus"
            return
        self.dialog = MDDialog(
            title="Fingerprint Verification",
            text="Verify fingerprint to mark IN",
            buttons=[
                MDFlatButton(
                    text="VERIFY",
                    on_release=lambda x: self.start_camera("IN")
                ),
            ],
        )
        self.dialog.open()
    def start_camera(self, action):
        self.dialog.dismiss()
        self.root.ids.camera_text.text = "Face verification in progress..."
    # Camera open FIRST
        threading.Thread(target=self.open_camera).start()
    # After camera duration (~5 sec), then update UI + toast
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.after_camera(action), 5)
    # ===== MARK OUT =====
    def mark_out(self):
        self.check_new_day()

        if not self.in_done:
            self.root.ids.status_text.text = "❌ Please mark IN first"
            return
        if self.out_done:
            self.root.ids.status_text.text = "❌ Already marked OUT"
            return
        if not self.is_inside_college():
            self.root.ids.status_text.text = "❌ Not inside college campus"
            return
        self.dialog = MDDialog(
            title="Fingerprint Verification",
            text="Verify fingerprint to mark OUT",
            buttons=[
                MDFlatButton(
                    text="VERIFY",
                    on_release=lambda x: self.start_camera("OUT")
                ),
            ],
        )
        self.dialog.open()
    def after_camera(self, action):
        now = datetime.now().strftime("%I:%M %p")
        if action == "IN":
            self.in_done = True
            self.root.ids.status_text.text = f"IN marked at {now}"
            toast("✅ Mark In successful")
        else:
            self.out_done = True
            self.root.ids.status_text.text = f"OUT marked at {now}"
            toast("✅ Mark Out successful")
        self.root.ids.camera_text.text = "Verification completed"
AttendanceApp().run()
