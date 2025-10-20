

import os


class Config:
    SECRET_KEY = 'supersecretkey'  # مفتاح التشفير للجلسة
    DATABASE = os.path.join(
        os.path.dirname(__file__),
        'instance',
        'freezone.sqlite'
    )
