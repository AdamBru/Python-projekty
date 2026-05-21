import datetime
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from database import DatabaseConnection
from tools import load_groups_list, load_people_list

def edit_group_window(app, root: tk.Tk, group_id=None, initialvalue=None):	
	while True:
		if group_id and initialvalue:
			title = "Edycja grupy"
			prompt = "Nowa nazwa grupy"
		else:
			title = "Tworzenie grupy"
			prompt = "Nazwa nowej grupy"

		group_name = simpledialog.askstring(parent=root, title=title, prompt=prompt, initialvalue=initialvalue)

		if group_name is None: 
			return
		
		group_name = group_name.strip()

		if group_name == "":
			messagebox.showwarning(title="", message="Nazwa grupy nie może być pusta.")
			continue
		
		if group_id is None:
			DatabaseConnection().group_add(group_name=group_name)
		else: 
			DatabaseConnection().group_update(group_id=group_id, group_name=group_name)
		
		load_groups_list(app=app)
		app.groups_tree.selection_set(0)

		return

def delete_item(app, mode: str, item_id: int):
	if mode == "group":
		title = "Usuwanie grupy"
		message = "Czy na pewno chcesz usunąć tę grupę?"
	elif mode == "person":
		title = "Usuwanie osoby"
		message = "Czy na pewno chcesz usunąć tę osobę?"

	choice = messagebox.askokcancel(title=title, message=message)

	if choice:
		if mode == "group":
			app.db.group_delete(item_id)
			load_groups_list(app=app)
		elif mode == "person":
			app.db.person_delete(item_id)
			load_people_list(app=app, group_id=app.groups_tree.selection()[0])
	else: 
		return


def edit_person_window(app, root: tk.Tk, person_id=None):
	edit_window = tk.Toplevel(root)
	edit_window.transient(root)
	edit_window.grab_set()
	edit_window.resizable(False, False)
	if person_id:
		edit_window.title("Edycja kontaktu")
	else:
		edit_window.title("Nowy kontakt")

	# --- słownik z listą grup ---
	groups_dict = {"Wszyscy (brak grupy)": None}
	groups = app.db.group_select()
	for group in groups:
		groups_dict.update({group['group_name']: group['id']})
	
	person = {}
	if person_id:
		person = app.db.person_select(person_id=person_id)
	
	def safe_get(data, key):
		return data[key] if data and data[key] else ""

	first_name = tk.StringVar(value=safe_get(person, "first_name"))
	last_name = tk.StringVar(value=safe_get(person, "last_name"))
	phone_number = tk.StringVar(value=safe_get(person, "phone_number"))
	email_address = tk.StringVar(value=safe_get(person, "email_address"))
	email_address = tk.StringVar(value=safe_get(person, "email_address"))
	birthday = tk.StringVar(value=safe_get(person, "birthday"))

	group_id = safe_get(person, "group_id")
	
	edit_window_frame = ttk.Frame(edit_window)
	edit_window_frame.pack(padx=20, pady=10)

	first_name_label = ttk.Label(edit_window_frame, text="Imię")
	first_name_label.grid(row=0, column=0, sticky="e", padx=(0, 10))
	
	first_name_entry = tk.Entry(edit_window_frame, textvariable=first_name)
	first_name_entry.grid(row=0, column=1, sticky="ew")

	last_name_label = ttk.Label(edit_window_frame, text="Nazwisko")
	last_name_label.grid(row=1, column=0, sticky="e", padx=(0, 10))
	
	last_name_entry = tk.Entry(edit_window_frame, textvariable=last_name)
	last_name_entry.grid(row=1, column=1, sticky="ew")

	phone_label = ttk.Label(edit_window_frame, text="Telefon")
	phone_label.grid(row=2, column=0, sticky="e", padx=(0, 10))
	
	phone_entry = tk.Entry(edit_window_frame, textvariable=phone_number)
	phone_entry.grid(row=2, column=1, sticky="ew")

	email_label = ttk.Label(edit_window_frame, text="E-mail")
	email_label.grid(row=3, column=0, sticky="e", padx=(0, 10))
	
	email_entry = tk.Entry(edit_window_frame, textvariable=email_address)
	email_entry.grid(row=3, column=1, sticky="ew")

	birthday_label = ttk.Label(edit_window_frame, text="Urodziny")
	birthday_label.grid(row=4, column=0, sticky="ne", padx=(0, 10))
	
	birthday_entry_frame = ttk.Frame(edit_window_frame)
	birthday_entry_frame.columnconfigure(0, weight=1)
	birthday_entry_frame.grid(row=4, column=1, sticky="ew")

	birthday_entry = tk.Entry(birthday_entry_frame, textvariable=birthday)
	birthday_entry.grid(row=0, column=0, sticky="ew")
	ttk.Label(birthday_entry_frame, text="format: rrrr-mm-dd", foreground="#aaa", font=(None, 9)).grid(row=1, column=0, sticky="nw")

	group_label = ttk.Label(edit_window_frame, text="Grupa")
	group_label.grid(row=5, column=0, sticky="e", padx=(0, 10))
	
	group_entry = ttk.Combobox(edit_window_frame, state="readonly", values=list(groups_dict.keys()))
	group_entry.grid(row=5, column=1, sticky="ew")

	buttons_frame = ttk.Frame(edit_window_frame)
	buttons_frame.grid(row=6, column=0, columnspan=2)

	cancel_button = ttk.Button(buttons_frame, text="Anuluj")
	cancel_button.config(command=edit_window.destroy)
	cancel_button.grid(row=0, column=0, padx=10)

	save_button = ttk.Button(buttons_frame, text="Zapisz")
	save_button.grid(row=0, column=1, padx=10)


	# --- wybranie początkowego zaznaczenia grupy ---
	selected_group = "Wszyscy (brak grupy)"

	for name, gid in groups_dict.items():
		if gid == group_id:
			selected_group = name
			break

	group_entry.set(selected_group)

	# --- ustawienie rozmiaru kolumn i wierszy ---
	col_count, row_count = edit_window_frame.grid_size()
	for col in range(col_count):
		if col % 2 != 0:
			edit_window_frame.columnconfigure(col, minsize=270)
	for row in range(row_count):
		edit_window_frame.rowconfigure(row, minsize=35)

	# --- wyśrodkowanie okna modalnego względem okna głównego ---
	edit_window.update_idletasks()

	root_x = root.winfo_x()
	root_y = root.winfo_y()
	root_width = root.winfo_width()
	root_height = root.winfo_height()

	edit_window_width = edit_window.winfo_width()
	edit_window_height = edit_window.winfo_height()

	pos_x = root_x + (root_width // 2) - (edit_window_width // 2)
	pos_y = root_y + (root_height // 2) - (edit_window_height // 2)

	edit_window.geometry(f"+{pos_x}+{pos_y}")

	def on_save():
		if not first_name_entry.get().strip():
			messagebox.showinfo(parent=edit_window, title="Błąd zapisu", message="Pole Imię nie może być puste.")
			return

		birthday_value = birthday_entry.get().strip()
		if birthday_value:
			try:
				datetime.date.fromisoformat(birthday_value)
			except ValueError:
				messagebox.showinfo(
					parent=edit_window,
					title="Błąd zapisu",
					message="Data musi być w formacie \nrrrr-mm-dd"
				)
				return
		
		if person_id:
			edited_person_id = app.db.person_update(
									first_name=first_name_entry.get(),
									last_name=last_name_entry.get(),
									phone_number=phone_entry.get(),
									email_address=email_entry.get(),
									birthday=birthday_entry.get(),
									group_id=groups_dict[group_entry.get()],
									person_id=person_id
								)
		else:
			edited_person_id = app.db.person_add(
									first_name=first_name_entry.get().strip(),
									last_name=last_name_entry.get().strip(),
									phone_number=phone_entry.get().strip(),
									email_address=email_entry.get().strip(),
									birthday=birthday_entry.get(),
									group_id=groups_dict[group_entry.get()]
								)

		app.groups_tree.selection_set(0)
		load_people_list(app=app, group_id=0)
		app.root.after(10, lambda: (
			app.people_tree.selection_set(str(edited_person_id)),
			app.people_tree.focus(str(edited_person_id)),
			app.people_tree.see(str(edited_person_id))
		))

		edit_window.destroy()

	save_button.config(command=on_save)