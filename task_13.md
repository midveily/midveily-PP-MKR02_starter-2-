# Завдання 13. Збереження файлу, що ламається (середнє)

Функція дописує текст до файлу налаштувань.

```python
from pathlib import Path

def save_config(path, text):
    p = Path(path)
    if p.exists():
        old = open(path).read()
    else:
        old = ""
    f = open(path, "w")
    f.write(old + text)
```

**Завдання.** Знайдіть щонайменше три проблеми, кожну поясніть (що саме може піти не так і за яких обставин) і напишіть виправлену версію функції.

**Обсяг:** до 10 речень і виправлений код.

---

Відповідь:
Перша проблема полягає в тому, що файли відкриваються через open(...) без контекстного менеджера with, тому дескриптори можуть закриватися із запізненням або залишатися відкритими при помилках, що на Windows здатне заблокувати доступ до файлу чи вичерпати ліміт дескрипторів у довготривалому процесі. Друга проблема — відсутність явного кодування (encoding="utf-8"), через що на системах із типовою локаллю, відмінною від UTF-8, читання або запис кирилиці чи спецсимволів може викликати UnicodeDecodeError або UnicodeEncodeError. Третя проблема — неатомарне перезаписування у режимі "w" після попереднього читання: якщо процес впаде між відкриттям на запис і завершенням f.write(...) або паралельно змінюватиметься файл, наявні налаштування можна пошкодити чи втратити, а також p.exists() не розрізняє звичайний файл і директорію. У виправленій версії файли читаються та записуються в with із encoding="utf-8", а запис виконується через тимчасовий файл у тій самій директорії з подальшою заміною os.replace(...) (і за потреби path.open("a", ...) замість читання-перезапису).

import os
from pathlib import Path
import tempfile


def save_config(path, text):
    p = Path(path)
    if p.is_dir():
        raise IsADirectoryError(f"Очікується шлях до файлу, а не директорії: {p}")

    old = ""
    if p.exists():
        with p.open("r", encoding="utf-8") as src:
            old = src.read()

    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=p.parent, prefix=".tmp_", suffix=".cfg")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as dst:
            dst.write(old + text)
            dst.flush()
            os.fsync(dst.fileno())
        os.replace(tmp_name, p)
    except Exception:
        Path(tmp_name).unlink(missing_ok=True)
        raise