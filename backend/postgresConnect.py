import psycopg2
from psycopg2.extras import RealDictCursor

def connectionOpen():
    #opening connection to postgres
    conn_string = "host='localhost' dbname='PetStagram' user='postgres' password='Admin'"

    try:
        conn = psycopg2.connect(conn_string)
        conn.set_client_encoding('UTF8')

        return conn

    except Exception as e:
        raise Exception(e)    

def connectionClose(conn):
    # closing connection
    conn.close()
    return       

def createTables():
    #followed the high level datamodel from part 1 of the project (except changed role video_maker to content_maker which had been forgotten to be changed in the picture)
    #creating tables to postgres if they aren't there
    conn = connectionOpen()
    cur = conn.cursor()

    #Created with ChatGPT but the code is slightly changed -> Changed further for the course project

    # Credentials kept apart from public content
    cur.execute("CREATE SCHEMA IF NOT EXISTS credentials")
    cur.execute("CREATE SCHEMA if NOT EXISTS content")

    #Users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.users (
        "user_id" SERIAL PRIMARY KEY,
        "display_name" TEXT UNIQUE NOT NULL,
        "role" TEXT NOT NULL CHECK( role IN ('watcher','content_maker','admin')),
        "can_comment" BOOLEAN NOT NULL DEFAULT TRUE,
        "is_banned" BOOLEAN NOT NULL DEFAULT FALSE
    )
    """)

    # user credentials
    #If user is deleted from content.users the the auth row that is connected to them is deleted too
    cur.execute("""
    CREATE TABLE IF NOT EXISTS credentials.auth (
        "user_id" INT PRIMARY KEY REFERENCES content.users(user_id) ON DELETE CASCADE,
        "username" TEXT UNIQUE NOT NULL ,
        "password_hash" TEXT NOT NULL
    )
    """)
    #Pictures
    #Zapihra could we use picture_id = MongoDB from PictureFile?
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.pictures(
        "picture_id" TEXT PRIMARY KEY,
        "owner_id" INT NOT NULL REFERENCES content.users(user_id) ON DELETE CASCADE,
        "title" TEXT NOT NULL,
        "is_private" BOOLEAN NOT NULL DEFAULT FALSE,
        "clicks" INT NOT NULL DEFAULT 0
    )
    """)

    #tag info
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.tags(
        "tag_id" SERIAL PRIMARY KEY,
        "tag_name" TEXT UNIQUE NOT NULL
    )
    """)

    #Connection between pictures and tags
    cur.execute("""
        CREATE TABLE IF NOT EXISTS content.picture_tags(
            "picture_id" TEXT REFERENCES content.pictures(picture_id) ON DELETE CASCADE,
            "tag_id" INT REFERENCES content.tags(tag_id) ON DELETE CASCADE,
            PRIMARY KEY (picture_id, tag_id)
        )
        """)

    #comments for pictures
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.comments(
        "comment_id" SERIAL PRIMARY KEY,
        "picture_id" TEXT NOT NULL REFERENCES content.pictures(picture_id) ON DELETE CASCADE,
        "user_id" INT NOT NULL REFERENCES content.users(user_id) ON DELETE CASCADE,
        "comment" TEXT NOT NULL,
        "is_hidden" BOOLEAN NOT NULL DEFAULT FALSE
    )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_comments_picture ON content.comments(picture_id)")

    conn.commit()
    cur.close()
    connectionClose(conn)

# load data olny the postgres data from petstagram_data folder 
def loadData():
    conn = connectionOpen()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM content.users")
    if cur.fetchone()[0]>0:
        print("There is data already")
        connectionClose(conn)
        return
# keep the same order as csv files 
    files = [("users.csv", "content.users (user_id, display_name, role, can_comment, is_banned)"),
             ("auth.csv", "credentials.auth (user_id, username, password_hash)"),
             ("pictures.csv", "content.pictures(picture_id, owner_id, title, is_private, clicks)"),
             ("tags.csv", "content.tags (tag_id, tag_name)"),
             ("picture_tags.csv", "content.picture_tags (picture_id, tag_id)"),
             ("comments.csv", "content.comments (comment_id, picture_id, user_id, comment, is_hidden)"),
             ]
    for fileName, name in files:
        with open("../petstagram_data/" + fileName, encoding="utf-8") as f:
            cur.copy_expert(f"COPY {name} FROM STDIN WITH (FORMAT csv, HEADER true)", f)

# Because ids come from the csv the serial counter need to be moved past the highest id https://www.geeksforgeeks.org/postgresql/postgresql-serial/
    cur.execute("SELECT setval(pg_get_serial_sequence('content.users', 'user_id'), (SELECT MAX(user_id) FROM content.users))")
    cur.execute("SELECT setval(pg_get_serial_sequence('content.tags', 'tag_id'), (SELECT MAX(tag_id) FROM content.tags))")
    cur.execute("SELECT setval(pg_get_serial_sequence('content.comments', 'comment_id'), (SELECT MAX(comment_id) FROM content.comments))")

    conn.commit()
    cur.close()
    connectionClose(conn)

    print("Data loaded")

#Get all pictures by most viewed and by role (if pirvated then only admin can see)
def getAllPictures(role="watcher"):
    conn = connectionOpen()
    cur =conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT p.picture_id, p.title, p.is_private, p.clicks, u.display_name AS owner
        FROM content.pictures p
        JOIN content.users u ON u.user_id = p.owner_id
        WHERE (%s = 'admin' OR p.is_private = FALSE)
        ORDER BY p.clicks DESC
    """, (role,))
    rows = cur.fetchall()
    connectionClose(conn)
    return rows

#Get pictures by title or tag. If the picture is privated then only admin can see
def searchPictures(q="", by="title", role="watcher"):
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    searchQuery = """
        SELECT DISTINCT p.picture_id, p.title, p.is_private, p.clicks, u.display_name AS owner
        FROM content.pictures p
        JOIN content.users u ON u.user_id = p.owner_id
        LEFT JOIN content.picture_tags pt ON pt.picture_id = p.picture_id
        LEFT JOIN content.tags t ON t.tag_id = pt.tag_id
        WHERE (%s = 'admin' OR p.is_private = FALSE)
    """
    if by =="tag":
        searchQuery += " AND t.tag_name ILIKE %s"
    else:
        searchQuery += " AND p.title ILIKE %s"
    searchQuery += " ORDER BY p.clicks DESC LIMIT 50"
    cur.execute(searchQuery, (role, f"%{q}%"))
    rows = cur.fetchall()
    connectionClose(conn)
    return rows

#get picture status of isprivate
def getPictureStatus():
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    searchQuery = """SELECT DISTINCT p.picture_id FROM content.pictures p WHERE (p.is_private = true)"""
    cur.execute(searchQuery)
    rows = cur.fetchall()
    connectionClose(conn)
    return rows

#Get picture page info and count it as +1 view (click)
def getPicture(picture_id, role="watcher"):
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("UPDATE content.pictures SET clicks = clicks + 1 WHERE picture_id = %s", (picture_id,))
    cur.execute("""
        SELECT p.picture_id, p.title, p.is_private, p.clicks, p.owner_id, u.display_name AS owner,
        ARRAY (SELECT t.tag_name from content.picture_tags pt JOIN content.tags t ON t.tag_id = pt.tag_id WHERE pt.picture_id = p.picture_id) AS tags
        FROM content.pictures p
        JOIN content.users u ON u.user_id = p.owner_id
        WHERE p.picture_id = %s
    """, (picture_id,))
    row = cur.fetchone()
    conn.commit()
    connectionClose(conn)
    if row is None or (row["is_private"] and role != "admin"):
        return None
    return row

#Get comments linked to picture hide privated (admin can see hidden comments)
def getComments(picture_id, role="watcher"):
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT c.comment_id, c.useR_id, c.comment, c.is_hidden, u.display_name AS user_name
        FROM content.comments c JOIN content.users u ON u.user_id = c.user_id
        WHERE c.picture_id = %s AND (%s = 'admin' OR c.is_hidden = FALSE)
        Order BY c.comment_id
    """, (picture_id, role))
    rows = cur.fetchall()
    connectionClose(conn)
    return rows

#Adding a comment to the picture if user has the right to comment
def addComment(user_id, picture_id, text):
    conn = connectionOpen()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT role, can_comment, is_banned FROM content.users WHERE user_id = %s FOR SHARE
        """,(user_id,))
        user = cur.fetchone()
        if user is None:
            return False, "User not found"
        role, can_comment, is_banned = user
        if role == "admin" or not can_comment or is_banned:
            return False, "User can't comment"
        cur.execute("""
            SELECT 1 FROM content.pictures WHERE picture_id = %s FOR SHARE
        """,(picture_id,))
        if cur.fetchone() is None:
            return False, "Picture does not exists"
        cur.execute("""
            INSERT INTO content.comments (picture_id, user_id, comment) VALUES (%s, %s, %s) RETURNING comment_id
        """, (picture_id, user_id, text))
        comment_id = cur.fetchone()[0]
        conn.commit()
        return True, comment_id
    finally:
        conn.rollback()
        connectionClose(conn)

#Delete comment. Only user who made the comment can delete their comment, picture owner can delete comments under their picture and admin can delete all comments
def deletComment(comment_id, user_id):
    conn = connectionOpen()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT c.user_id, p.owner_id
            FROM content.comments c 
            JOIN content.pictures p ON p.picture_id = c.picture_id
            WHERE c.comment_id =%s
            FOR UPDATE OF c """, (comment_id,))
        row = cur.fetchone()
        if row is None:
            return False, "Comment not found"
        author_id, owner_id = row

        cur.execute("""SELECT role, is_banned FROM content.users WHERE user_id =%s""", (user_id,))
        user = cur.fetchone()
        if user is None:
            return False, "User is not found"
        role, is_banned = user

        allowed = (role == "admin") or (not is_banned and user_id in (author_id, owner_id))
        if not allowed:
            return False, "not allowed to delete this comment"

        cur.execute("""DELETE FROM content.comments WHERE comment_id = %s""", (comment_id,))
        conn.commit()
        return True, comment_id
    finally:
        conn.rollback()
        connectionClose(conn)

#Get status of one user
def getUser(user_id):
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""SELECT user_id, display_name, role, can_comment, is_banned FROM content.users WHERE user_id = %s""", (user_id,))
    row = cur.fetchone()
    connectionClose(conn)
    return row

# Admin can search users. No credentials shown in user info
def searchUsers(q=""):
    conn = connectionOpen()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT user_id, display_name, role, can_comment, is_banned
        FROM content.users WHERE display_name ILIKE %s
        ORDER BY user_id
    """, (f"%{q}%",))
    rows = cur.fetchall()
    connectionClose(conn)
    return rows

# Table and column name are set don't use user input
def _setFlag(table, column, keyColumn, key, value):
    conn = connectionOpen()
    cur = conn.cursor()
    cur.execute(f"UPDATE {table} SET {column} = %s WHERE {keyColumn} = %s", (value, key))
    change = cur.rowcount
    conn.commit()
    connectionClose(conn)
    return change == 1

#diable and able commenting for user
def setCanComment(user_id, value):
    return _setFlag("content.users", "can_comment", "user_id", user_id, value)

#Ban and un band user
def setBanned(user_id, value):
    return _setFlag("content.users", "is_banned", "user_id", user_id, value)

#Hide and show pictures
def setPrivate(picture_id, value):
    return _setFlag("content.pictures", "is_private", "picture_id", picture_id, value)
