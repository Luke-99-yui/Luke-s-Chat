import os
from flask import Flask
from flask_socketio import SocketIO, emit

app = Flask(__name__)
# Web公開用に全ての接続を許可
socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('message')
def handle_message(data):
    # 受信したメッセージを全員に転送（これで相手の画面に届く）
    print(f"受信: {data}")
    emit('iga_render', data, broadcast=True)

if __name__ == '__main__':
    # Webサービス（Render等）が自動で割り当てるポート番号を使う
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port)