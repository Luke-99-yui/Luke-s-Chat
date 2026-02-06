import customtkinter as ctk
import socketio
from PIL import Image
import os, json, qrcode, time
from datetime import datetime

# --- 設定 ---
# Web公開前は "http://localhost:5000" でテスト
# 公開後は "https://あなたのサービス名.onrender.com" に書き換え
SERVER_URL = "http://localhost:5000" 

sio = socketio.Client()

class IgaMessenger(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("IGA Messenger")
        self.geometry("450x800")
        
        self.current_user = f"User_{os.getpid()}"
        self.message_labels = {}

        # サーバーからデータが届いた時の処理
        @sio.on('iga_render')
        def on_iga_render(data):
            # 1. 普通のチャット受信
            if data["type"] == "chat" and data["user"] != self.current_user:
                self.after(0, lambda: self.add_bubble(data["msg"], is_me=False, sender=data["user"]))
                # 読んだことをサーバー経由で相手に伝える（既読信号）
                sio.emit('message', {"type": "read", "msg_id": data["msg_id"], "user": self.current_user})
            
            # 2. 既読信号の受信
            elif data["type"] == "read" and data["msg_id"] in self.message_labels:
                self.after(0, lambda: self.message_labels[data["msg_id"]].configure(text="既読"))

        self.setup_ui()
        self.connect_web()

    def connect_web(self):
        try:
            if not sio.connected:
                sio.connect(SERVER_URL)
        except:
            print("サーバーに接続できません（Web上が止まっているかURLが違います）")

    def send_iga(self):
        txt = self.entry.get().strip()
        if txt and sio.connected:
            msg_id = f"iga_{time.time()}"
            self.add_bubble(txt, is_me=True, msg_id=msg_id)
            # サーバーへ送信
            sio.emit('message', {
                "type": "chat",
                "msg_id": msg_id,
                "user": self.current_user,
                "msg": txt
            })
            self.entry.delete(0, 'end')

    def add_bubble(self, text, is_me=True, msg_id=None, sender=None):
        align = "e" if is_me else "w"
        color = "#28a745" if is_me else "white"
        
        frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        frame.grid(sticky=align, pady=5, padx=15)
        
        if not is_me:
            ctk.CTkLabel(frame, text=sender, font=("Arial", 10)).pack(anchor="w")

        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(side="right" if is_me else "left")

        if is_me:
            lbl_read = ctk.CTkLabel(content, text="", font=("Arial", 10), text_color="gray")
            lbl_read.pack(side="bottom", anchor="e")
            self.message_labels[msg_id] = lbl_read

        ctk.CTkLabel(content, text=text, fg_color=color, text_color="black" if not is_me else "white",
                    corner_radius=15, padx=12, pady=8).pack()

    def setup_ui(self):
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="#F0F0F0")
        self.scroll.pack(fill="both", expand=True)
        self.scroll.grid_columnconfigure(0, weight=1)

        input_f = ctk.CTkFrame(self, fg_color="white", height=80)
        input_f.pack(fill="x", side="bottom")
        
        self.entry = ctk.CTkEntry(input_f, placeholder_text="IGAでメッセージ...")
        self.entry.pack(side="left", fill="x", expand=True, padx=10, pady=20)
        self.entry.bind("<Return>", lambda e: self.send_iga())
        
        ctk.CTkButton(input_f, text="送信", width=60, command=self.send_iga, fg_color="#28a745").pack(side="right", padx=10)

if __name__ == "__main__":
    IgaMessenger().mainloop()