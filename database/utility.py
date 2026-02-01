from database.connection import database_config, cursor

def addUser(username, email, password):
    cursor.execute(
        "INSERT INTO users(username, email, password) VALUES(%s,%s,%s)",
        (username, email, password)
    )
    database_config.commit()
    return True


def checkUserStatus(username):
    cursor.execute("SELECT userid FROM users WHERE email=%s", (username,))
    return cursor.fetchone() is not None


def getPasswordFromDB(username):
    cursor.execute("SELECT password FROM users WHERE email=%s", (username,))
    return cursor.fetchone()[0]


def updatePassword(email, password):
    cursor.execute(
        "UPDATE users SET password=%s WHERE email=%s",
        (password, email)
    )
    database_config.commit()
    return True


def addNotesInDB(email, title, content):
    cursor.execute(
        "INSERT INTO notes(email, title, content) VALUES(%s,%s,%s)",
        (email, title, content)
    )
    database_config.commit()
    return True


def getNotesFromDB(email):
    cursor.execute("SELECT * FROM notes WHERE email=%s", (email,))
    return cursor.fetchall()


def getNoteById(note_id):
    cursor.execute("SELECT * FROM notes WHERE noteid=%s", (note_id,))
    return cursor.fetchone()


def updateNoteInDB(note_id, title, content):
    cursor.execute(
        "UPDATE notes SET title=%s, content=%s WHERE noteid=%s",
        (title, content, note_id)
    )
    database_config.commit()
    return True


def deleteNoteFromDB(note_id):
    cursor.execute("DELETE FROM notes WHERE noteid=%s", (note_id,))
    database_config.commit()
    return True
