import sqlite3

def setup_db():
    conn = sqlite3.connect('jamikifund.db')
    cursor = conn.cursor()

    # Check if columns exist in projects
    cursor.execute('PRAGMA table_info(projects)')
    cols = [row[1] for row in cursor.fetchall()]

    if 'max_volunteers' not in cols:
        cursor.execute('ALTER TABLE projects ADD COLUMN max_volunteers INTEGER DEFAULT 10 NOT NULL')
        print("Added max_volunteers")
    if 'volunteers_count' not in cols:
        cursor.execute('ALTER TABLE projects ADD COLUMN volunteers_count INTEGER DEFAULT 0 NOT NULL')
        print("Added volunteers_count")
    if 'volunteer_type' not in cols:
        cursor.execute('ALTER TABLE projects ADD COLUMN volunteer_type TEXT DEFAULT "general" NOT NULL')
        print("Added volunteer_type")
    if 'requirements' not in cols:
        cursor.execute('ALTER TABLE projects ADD COLUMN requirements TEXT')
        print("Added requirements")

    # Create volunteer_participations table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS volunteer_participations (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            user_name TEXT NOT NULL,
            user_avatar TEXT,
            status TEXT DEFAULT "active" NOT NULL,
            joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            completed_at DATETIME,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(user_id, project_id)
        )
    ''')
    print("Created volunteer_participations table if not exists")

    conn.commit()
    conn.close()
    print("Database setup completed successfully!")

if __name__ == '__main__':
    setup_db()
