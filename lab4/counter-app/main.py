import errno
import fcntl
import os
import socket
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()
PORT = int(os.getenv("PORT") or "5000")
DATA_FILE = Path(os.getenv("DATA_FILE") or "/data/counter.txt")
CONTAINER = socket.gethostname()
SERVICE = os.getenv("SERVICE_NAME") or CONTAINER

app = Flask(__name__)
app.json.ensure_ascii = False


def read_count():
    try:
        return int(DATA_FILE.read_text(encoding="utf-8").strip())
    except FileNotFoundError:
        return 0


def save_count(count):
    temp_file = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    temp_file.write_text(str(count) + "\n", encoding="utf-8")
    temp_file.replace(DATA_FILE)


def response(count, error=None):
    data = {"count": count, "container": CONTAINER, "service": SERVICE, "file": str(DATA_FILE)}
    if error:
        data["error"] = error
        return jsonify(data), 500
    return jsonify(data)


@app.get("/")
@app.get("/count")
def counter():
    count = None
    try:
        if request.path == "/count":
            return response(read_count())

        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        lock_file = DATA_FILE.with_name(DATA_FILE.name + ".lock")
        with lock_file.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            count = read_count()
            save_count(count + 1)
        return response(count + 1)
    except ValueError:
        return response(None, "В файле счётчика должно быть целое число.")
    except OSError as error:
        if count is None and error.errno in (errno.ENOENT, errno.EACCES):
            try:
                count = read_count()
            except (OSError, ValueError):
                pass
        if error.errno == errno.EROFS:
            return response(count, "Запись запрещена: том доступен только для чтения.")
        if error.errno == errno.EACCES:
            return response(count, "Нет прав для записи в файл счётчика.")
        return response(count, f"Ошибка доступа к файлу: {error.strerror}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, threaded=False)
