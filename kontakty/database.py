import sqlite3

class DatabaseConnection:
	
	# --- rozpoczęcie połączenia z bazą danych ---
	def __init__(self):
		self.conn = sqlite3.connect('contacts.db')
		self.conn.row_factory = sqlite3.Row
		self.cursor = self.conn.cursor()
		self.cursor.execute("PRAGMA foreign_keys = ON")

		self.create_tables()

	def create_tables(self):
		self.cursor.execute("""
			CREATE TABLE IF NOT EXISTS people (
				id INTEGER PRIMARY KEY AUTOINCREMENT, 
				first_name TEXT NOT NULL, 
				last_name TEXT, 
				phone_number TEXT, 
				email_address TEXT, 
				birthday TEXT,
				group_id INTEGER,
				FOREIGN KEY(group_id) REFERENCES groups(id)
			)
		""")
		
		self.cursor.execute("""
			CREATE TABLE IF NOT EXISTS groups (
				id INTEGER PRIMARY KEY AUTOINCREMENT, 
				group_name TEXT NOT NULL
			)
		""")
		
		self.conn.commit()

	# --- obsługa context manager (`with`) ---
	def __enter__(self):
		return self
	
	def __exit__(self, exc_type, exc_value, traceback):
		self.close()

	# --- zakończenie połączenia z bazą danych ---
	def close(self):
		self.conn.close()

	# ========================================
	# Operacje na tabeli `people`
	# ========================================

	# --- odczytywanie danych ---
	# Użycie:
	# 	- wyświetlanie szczegółów osoby:		person_select(person_id=x)
	# 	- wyświetlanie listy osób dla grupy:	person_select(group_id=y)
	# 	- wyświetlanie listy wszystkich osób:	person_select()
	def person_select(self, person_id=None, group_id=None):
		# lista wszystkich osób
		if person_id is None and group_id is None:
			sql_str = """SELECT id, first_name, last_name FROM people
						 ORDER BY last_name COLLATE NOCASE, first_name COLLATE NOCASE"""
			self.cursor.execute(sql_str)
			return self.cursor.fetchall()

		# lista osób w grupie
		elif person_id is None and group_id is not None:
			sql_str = """SELECT id, first_name, last_name FROM people WHERE group_id = ?
						 ORDER BY last_name COLLATE NOCASE, first_name COLLATE NOCASE"""
			self.cursor.execute(sql_str, (group_id,))
			return self.cursor.fetchall()

		# szczegóły osoby
		elif person_id is not None and group_id is None:
			sql_str = "SELECT p.*, g.group_name FROM people p LEFT JOIN groups g ON p.group_id = g.id WHERE p.id = ?"
			self.cursor.execute(sql_str, (person_id,))
			return self.cursor.fetchone()

	# --- wyszukiwanie osoby ---
	def person_search(self, search_string):
		search_string += "%"
		self.cursor.execute("""
			SELECT id, first_name, last_name FROM people
			WHERE last_name LIKE ? OR first_name LIKE ?
			ORDER BY last_name COLLATE NOCASE, first_name COLLATE NOCASE
		""", (search_string, search_string))

		return self.cursor.fetchall()

	# --- dodawanie osoby ---
	def person_add(self, first_name, last_name=None, phone_number=None, email_address=None, birthday=None, group_id=None):
		self.cursor.execute("""
			INSERT INTO people (
				first_name, 
				last_name, 
				phone_number, 
				email_address, 
				birthday,
				group_id
			) 
			VALUES (?, ?, ?, ?, ?, ?)
		""", (
			first_name, 
			last_name, 
			phone_number, 
			email_address, 
			birthday,
			group_id
		))

		self.conn.commit()
		
		return self.cursor.lastrowid

	# --- edytowanie osoby ---
	def person_update(self, person_id, first_name, last_name=None, phone_number=None, email_address=None, birthday=None, group_id=None):
		self.cursor.execute("""
			UPDATE people SET 
				first_name = ?, 
				last_name = ?, 
				phone_number = ?, 
				email_address = ?, 
				birthday = ?,
				group_id = ? 
			WHERE id = ?
		""", (
			first_name, 
			last_name, 
			phone_number, 
			email_address, 
			birthday, 
			group_id, 
			person_id
		))

		self.conn.commit()

		return person_id

	# --- usuwanie osoby ---
	def person_delete(self, person_id):
		self.cursor.execute("""
			DELETE FROM people 
			WHERE id = ?
		""", (person_id,))

		self.conn.commit()

	# ========================================
	# Operacje na tabeli `groups`
	# ========================================

	# --- odczytywanie danych ---
	def group_select(self):
		self.cursor.execute("SELECT * FROM groups")
		return self.cursor.fetchall()

	# --- dodawanie grupy ---
	def group_add(self, group_name):
		self.cursor.execute("""
			INSERT INTO groups (group_name) VALUES (?)
		""", (group_name,))

		self.conn.commit()

	# --- edytowanie grupy ---
	def group_update(self, group_id, group_name):
		self.cursor.execute("""
			UPDATE groups SET group_name = ? WHERE id = ?
		""", (group_name, group_id))

		self.conn.commit()

	# --- usuwanie grupy ---
	def group_delete(self, group_id):
		self.cursor.execute("""
			DELETE FROM groups
			WHERE id = ?
		""", (group_id,))

		self.conn.commit()