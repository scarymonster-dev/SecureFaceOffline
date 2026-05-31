import cv2
import os
import numpy as np
import customtkinter as ctk
from PIL import Image, ImageTk

from recognition import OfflineFaceEngine
from liveness import LivenessEngine
from database import SecureOfflineDatabase

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue") 

class SystematicSecureUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("BIOMETRIC SHIELD // Secure Offline Verification System")
        self.geometry("1150x700")
        self.resizable(False, False)
        self.configure(fg_color="#F4F6F9")

        self.face_engine = OfflineFaceEngine()
        self.liveness_engine = LivenessEngine()
        self.db_vault = SecureOfflineDatabase()

        self.camera_stream = None
        self.is_liveness_verified = False
        self.frame_counter = 0 

        self.create_layout()
        self.start_camera()

    def create_layout(self):
        self.header_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", height=70, corner_radius=0, border_color="#E2E8F0", border_width=1)
        self.header_frame.pack(side="top", fill="x")
        self.header_frame.pack_propagate(False)
        
        self.title_label = ctk.CTkLabel(self.header_frame, text="CORE BIOMETRIC CORE ENGINE", font=ctk.CTkFont(family="Arial", size=20, weight="bold"), text_color="#0F172A")
        self.title_label.pack(side="left", padx=30)

        self.status_badge = ctk.CTkLabel(self.header_frame, text="🛡️ LOCAL SECURITY ENCLAVE ACTIVE", font=ctk.CTkFont(family="Arial", size=12, weight="bold"), text_color="#10B981")
        self.status_badge.pack(side="right", padx=30)

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=30, pady=25)

        self.left_panel = ctk.CTkFrame(self.main_container, fg_color="#FFFFFF", width=660, height=520, corner_radius=8, border_color="#E2E8F0", border_width=1)
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 15))

        self.panel_header_left = ctk.CTkLabel(self.left_panel, text="LIVE SENSOR CAPTURE FEED", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B")
        self.panel_header_left.pack(anchor="w", padx=20, pady=(15, 5))

        self.video_canvas = ctk.CTkLabel(self.left_panel, text="", fg_color="#E2E8F0")
        self.video_canvas.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.right_panel = ctk.CTkFrame(self.main_container, fg_color="#FFFFFF", width=400, corner_radius=8, border_color="#E2E8F0", border_width=1)
        self.right_panel.pack(side="right", fill="both", padx=(15, 0))

        self.panel_title = ctk.CTkLabel(self.right_panel, text="Control Operations", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A")
        self.panel_title.pack(anchor="w", padx=25, pady=(20, 5))

        self.panel_subtitle = ctk.CTkLabel(self.right_panel, text="Manage local database registries and verification tests.", font=ctk.CTkFont(size=12), text_color="#64748B")
        self.panel_subtitle.pack(anchor="w", padx=25, pady=(0, 15))

        self.user_input = ctk.CTkEntry(self.right_panel, placeholder_text="Enter Registration Identity UID...", height=40, fg_color="#F8FAFC", text_color="#0F172A", border_color="#CBD5E1", corner_radius=4)
        self.user_input.pack(fill="x", padx=25, pady=10)

        self.btn_register = ctk.CTkButton(self.right_panel, text="Register Identity", command=self.handle_registration, fg_color="#1E3A8A", hover_color="#172554", height=42, font=ctk.CTkFont(weight="bold"), corner_radius=4)
        self.btn_register.pack(fill="x", padx=25, pady=6)

        self.btn_verify = ctk.CTkButton(self.right_panel, text="Execute Verification Scan", command=self.handle_verification, fg_color="#0F172A", hover_color="#1E293B", height=42, font=ctk.CTkFont(weight="bold"), corner_radius=4)
        self.btn_verify.pack(fill="x", padx=25, pady=6)

        self.btn_reset = ctk.CTkButton(self.right_panel, text="Reset Current State Machine", command=self.reset_liveness_session, fg_color="transparent", text_color="#64748B", hover_color="#F1F5F9", height=35, border_width=1, border_color="#CBD5E1", corner_radius=4)
        self.btn_reset.pack(fill="x", padx=25, pady=(6, 15))

        self.log_title = ctk.CTkLabel(self.right_panel, text="SYSTEM DIAGNOSTICS LOG", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748B")
        self.log_title.pack(anchor="w", padx=25, pady=(5, 0))

        self.log_box = ctk.CTkTextbox(self.right_panel, fg_color="#0F172A", text_color="#38BDF8", font=ctk.CTkFont(family="Consolas", size=11), corner_radius=4)
        self.log_box.pack(fill="both", expand=True, padx=25, pady=(5, 20))
        
        self.write_log("SYSTEM STATUS: Anti-freeze safety engine active.")

    def write_log(self, text):
        self.log_box.insert("end", f"\n[WIN32_LOG] {text}")
        self.log_box.see("end")

    def start_camera(self):
        self.camera_stream = cv2.VideoCapture(0)
        # Force low-res input immediately at camera hardware level
        self.camera_stream.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera_stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.update_frame_loop()

    def update_frame_loop(self):
        ret, frame = self.camera_stream.read()
        if ret:
            frame = cv2.flip(frame, 1)
            self.frame_counter += 1

            hud_color = (0, 0, 220)
            status_text = "LIVENESS CRITERIA: UNVERIFIED (PENDING EYE BLINK)"

            if self.is_liveness_verified:
                hud_color = (0, 180, 0)
                status_text = "LIVENESS CRITERIA: VERIFIED (GENUINE SUBJECT)"

            # FIX: Only call the heavy AI mesh processing once every 4 frames (massive CPU break)
            if self.frame_counter % 4 == 0:
                h, w, _ = frame.shape
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mesh_results = self.face_engine.face_mesh.process(rgb_frame)

                if mesh_results.multi_face_landmarks:
                    landmarks = mesh_results.multi_face_landmarks[0]
                    if not self.is_liveness_verified:
                        blinked, _ = self.liveness_engine.check_blink(landmarks, w, h)
                        if blinked:
                            self.is_liveness_verified = True
                            self.write_log("EVENT: Valid blink captured. Session authorized.")

            cv2.putText(frame, status_text, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5, hud_color, 2)
            
            # Draw a subtle target box in the center
            h, w, _ = frame.shape
            cv2.rectangle(frame, (int(w*0.25), int(h*0.15)), (int(w*0.75), int(h*0.85)), (226, 232, 240), 1)

            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            img_tk = ImageTk.PhotoImage(image=img)
            self.video_canvas.configure(image=img_tk)
            self.video_canvas._image = img_tk

        # FIX: Extended from 15ms to 35ms giving the system time to handle frames smoothly
        self.after(35, self.update_frame_loop)

    def handle_registration(self):
        user_id = self.user_input.get().strip()
        if not user_id:
            self.write_log("CRITICAL: Identity UID field empty.")
            return

        ret, frame = self.camera_stream.read()
        if ret:
            frame = cv2.flip(frame, 1)
            vector = self.face_engine.extract_face_vector(frame)
            if vector is not None:
                success = self.db_vault.save_user(user_id, vector)
                if success:
                    self.write_log(f"REGISTRY: Encrypted structural vector for [{user_id}] stored successfully.")
                    self.user_input.delete(0, "end")
                else:
                    self.write_log("FAIL: Database exception writing block.")
            else:
                self.write_log("FAIL: Extraction scanner failed to isolate face.")

    def handle_verification(self):
        if not self.is_liveness_verified:
            self.write_log("SECURITY SHIELD: Denied. Subject must execute eye blink challenge.")
            return

        ret, frame = self.camera_stream.read()
        if ret:
            frame = cv2.flip(frame, 1)
            current_vector = self.face_engine.extract_face_vector(frame)
            
            if current_vector is None:
                self.write_log("FAIL: Scanner lost biometric alignment markers.")
                return

            all_profiles = self.db_vault.load_all_users()
            if not all_profiles:
                self.write_log("DATA WARNING: Target storage cluster holds 0 templates.")
                return

            highest_score = 0.0
            best_match_user = None

            for user_id, saved_vector_list in all_profiles.items():
                saved_vector = np.array(saved_vector_list)
                similarity = self.face_engine.calculate_similarity(saved_vector, current_vector)
                
                if similarity > highest_score:
                    highest_score = similarity
                    best_match_user = user_id

            if highest_score > 0.96:
                self.write_log(f"ACCESS SYSTEM: [SUCCESS] Verified: {best_match_user} (Conf: {highest_score:.4f})")
                self.show_success_panel(best_match_user, highest_score)
            else:
                self.write_log(f"ACCESS SYSTEM: [DENIED] Unknown face structural signature. Max Match: {highest_score:.4f}")

    def reset_liveness_session(self):
        self.is_liveness_verified = False
        self.liveness_engine.BLINK_COUNTER = 0
        self.write_log("COMMAND: System states reset. Testing tokens cleared.")

    def show_success_panel(self, user_name, confidence_score):
        dash = ctk.CTkToplevel(self)
        dash.title("Security Clear Validation Token")
        dash.geometry("460x260")
        dash.configure(fg_color="#FFFFFF")
        dash.transient(self) 
        dash.grab_set()

        header_lbl = ctk.CTkLabel(dash, text="ACCESS AUTHORIZATION DECREE", font=ctk.CTkFont(family="Arial", size=14, weight="bold"), text_color="#1E3A8A")
        header_lbl.pack(pady=(30, 15))

        details_frame = ctk.CTkFrame(dash, fg_color="#F8FAFC", border_color="#E2E8F0", border_width=1, corner_radius=4)
        details_frame.pack(fill="x", padx=40, pady=10, ipady=15)

        uid_lbl = ctk.CTkLabel(details_frame, text=f"IDENTIFIED SUBJECT:  {user_name.upper()}", font=ctk.CTkFont(family="Courier", size=12, weight="bold"), text_color="#0F172A")
        uid_lbl.pack(anchor="w", padx=20, pady=5)

        conf_lbl = ctk.CTkLabel(details_frame, text=f"CONFIDENCE MATCH:    {confidence_score:.4f}", font=ctk.CTkFont(family="Courier", size=12), text_color="#64748B")
        conf_lbl.pack(anchor="w", padx=20, pady=5)

        verified_badge = ctk.CTkLabel(dash, text="✔ OFF-GRID SYSTEM COMPLIANT MATCH", text_color="#10B981", font=ctk.CTkFont(size=11, weight="bold"))
        verified_badge.pack(pady=(15, 0))

    def destroy(self):
        if self.camera_stream and self.camera_stream.isOpened():
            self.camera_stream.release()
        super().destroy()

if __name__ == "__main__":
    app = SystematicSecureUI()
    app.mainloop()