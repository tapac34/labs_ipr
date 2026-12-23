import errno
import os
import socket
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()
PORT = int(os.getenv("PORT", "5000"))
DATA_FILE = Path(os.getenv("DATA_FILE", "/data/counter.txt"))
CONTAINER = socket.gethostname()

app = Flask(__name__)
app.json.ensure_ascii = False


def read_count():
    try:
        return int(DATA_FILE.read_text(encoding="utf-8").strip())
    except FileNotFoundError:
        return 0


def save_count(count):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Заменяем старый файл только после успешной записи нового значения.
    temp_file = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    temp_file.write_text(str(count) + "\n", encoding="utf-8")
    temp_file.replace(DATA_FILE)


def response(count, error=None):
    data = {"count": count, "container": CONTAINER, "file": str(DATA_FILE)}
    if error:
        data["error"] = error
        return jsonify(data), 500
    return jsonify(data)


@app.get("/")
@app.get("/count")
def counter():
    try:
        count = read_count()
    except ValueError:
        return response(None, "В файле счётчика должно быть целое число.")
    except OSError as error:
        return response(None, f"Ошибка чтения файла: {error.strerror}")

    if request.path == "/count":
        return response(count)

    try:
        save_count(count + 1)
    except OSError as error:
        if error.errno == errno.EROFS:
            return response(count, "Запись запрещена: том доступен только для чтения.")
        if error.errno == errno.EACCES:
            return response(count, "Нет прав для записи в файл счётчика.")
        return response(count, f"Ошибка записи файла: {error.strerror}")

    return response(count + 1)


if __name__ == "__main__":
    # Обрабатываем запросы по очереди, чтобы не потерять одновременные прибавления.
    app.run(host="0.0.0.0", port=PORT, threaded=False)
