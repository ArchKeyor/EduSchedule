import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQUIVOS_DIR = os.path.join(BASE_DIR, 'arquivos')
if not os.path.exists(ARQUIVOS_DIR):
    os.makedirs(ARQUIVOS_DIR)

class DataManager:
    @staticmethod
    def _get_filepath(filename):
        return os.path.join(ARQUIVOS_DIR, f"{filename}.json")

    @staticmethod
    def load(filename):
        filepath = DataManager._get_filepath(filename)
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []

    @staticmethod
    def save(filename, data):
        filepath = DataManager._get_filepath(filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
