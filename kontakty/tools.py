import datetime
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class PlaceholderEntry(ttk.Entry):
	def __init__(self, container, placeholder, *args, **kwargs):
		super().__init__(container, *args, style="Placeholder.TEntry", **kwargs)
		self.placeholder = placeholder

		self.insert("0", self.placeholder)
		self.bind("<FocusIn>", self._clear_placeholder)
		self.bind("<FocusOut>", self._add_placeholder)

	def _clear_placeholder(self, e):
		if self["style"] == "Placeholder.TEntry":
			self.delete("0", "end")
			self["style"] = "TEntry"

	def _add_placeholder(self, e):
		if not self.get():
			self.insert("0", self.placeholder)
			self["style"] = "Placeholder.TEntry"

# --- czyszczenie pola wyszukiwania ---
def clear_search(app):
	app.search_bar.delete(0, "end")
	app.search_bar._add_placeholder(None)
	load_people_list(app=app, group_id=app.groups_tree.selection()[0])

# --- wczytywanie listy grup ---
def load_groups_list(app):
	app.groups_tree.delete(*app.groups_tree.get_children())

	app.groups_tree.insert("", "end", iid=0, text="0", values=("Wszyscy",))
	app.groups_tree.selection_set(0)

	app.groups = app.db.group_select()

	for group in app.groups:
		app.groups_tree.insert("", "end", iid=group['id'], text=group['id'], values=(group['group_name'],))

# --- wczytywanie listy osob ---
def load_people_list(app, group_id=None, search_string=None):
	# usuwa elementy z listy osób
	app.people_tree.delete(*app.people_tree.get_children())

	if group_id is not None:
		if int(group_id) == 0:
			people_list = app.db.person_select()
		else:
			people_list = app.db.person_select(group_id=group_id)
		# czyszczenie szczegółów osoby podczas zmiany grupy
		for widget in app.details_panel_frame.winfo_children():
			widget.destroy()
	elif search_string is not None:
		people_list = app.db.person_search(search_string=search_string)
	else:
		people_list = app.db.person_select()

	# pogrubienie nazwiska na liście osób
	def to_bold_unicode(text):
		normal = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
		bold =   "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇"

		table = str.maketrans(normal, bold)
		return text.translate(table)

	for person in people_list:
		first = person['first_name'] or ""
		last = person['last_name'] or ""

		if first and last:
			full_name = f"{first} {to_bold_unicode(last)}"
		else:
			full_name = first or last

		app.people_tree.insert(
			"",
			"end",
			iid=person['id'],
			text=person['id'],
			values=(full_name,)
		)

# ========================================
# ----- wczytywanie szczegółów osoby -----
# ========================================
def load_details_panel(app):
	from edit_window import delete_item, edit_person_window

	selected = app.people_tree.selection()
	if not selected: return

	person_id = app.people_tree.selection()[0]
	
	# czyszczenie szczegółów osoby
	for widget in app.details_panel_frame.winfo_children():
		widget.destroy()

	person = app.db.person_select(person_id=person_id)
	# print(dict(person))
	
	first = person['first_name'] or ""
	last = person['last_name'] or ""
	if first and last:
		full_name = f"{first} {last}"
	else:
		full_name = first

	app.name_label = ttk.Label(app.details_panel_frame, text=full_name)
	app.name_label.config(font=(None, 16))
	app.name_label.grid(row=0, column=0, columnspan=2, pady=(30, 20))
	
	if person['phone_number']:
		app.phone_label = ttk.Label(app.details_panel_frame, text="Telefon")
		app.phone_label.grid(row=1, column=0, sticky="e", padx=(25, 5))
	
		app.phone_label_data = ttk.Label(app.details_panel_frame, text=person['phone_number'])
		app.phone_label_data.grid(row=1, column=1, sticky="we", padx=(5, 30))

		ttk.Separator(app.details_panel_frame, orient="horizontal").grid(row=2, column=0, columnspan=2, sticky="we", pady=5, padx=(15, 20))

	if person['email_address']:
		app.email_label = ttk.Label(app.details_panel_frame, text="E-mail")
		app.email_label.grid(row=3, column=0, sticky="e", padx=(25, 5))

		app.email_label_data = ttk.Label(app.details_panel_frame, text=person['email_address'])
		app.email_label_data.grid(row=3, column=1, sticky="we", padx=(5, 30))

		ttk.Separator(app.details_panel_frame, orient="horizontal").grid(row=4, column=0, columnspan=2, sticky="we", pady=5, padx=(15, 20))

	if person['birthday']:
		app.birthday_label = ttk.Label(app.details_panel_frame, text="Urodziny")
		app.birthday_label.grid(row=5, column=0, sticky="e", padx=(25, 5))

		date = datetime.date.fromisoformat(person['birthday']).strftime("%d.%m.%Y")
		app.birthday_label_data = ttk.Label(app.details_panel_frame, text=date)
		app.birthday_label_data.grid(row=5, column=1, sticky="we", padx=(5, 30))

		ttk.Separator(app.details_panel_frame, orient="horizontal").grid(row=6, column=0, columnspan=2, sticky="we", pady=5, padx=(15, 20))

	if person['group_name']:
		app.group_label = ttk.Label(app.details_panel_frame, text="Grupa")
		app.group_label.grid(row=7, column=0, sticky="e", padx=(25, 5))

		app.group_label_data = ttk.Label(app.details_panel_frame, text=person['group_name'])
		app.group_label_data.grid(row=7, column=1, sticky="we", padx=(5, 30))

	# --- przyciski pod szczegółami osoby ---
	app.details_panel_frame.rowconfigure(8, weight=1)
	app.buttons_frame = ttk.Frame(app.details_panel_frame)
	app.buttons_frame.grid(row=8, column=0, columnspan=2, sticky="sew")

	app.delete_button = ttk.Button(app.buttons_frame, text="-  Usuń")
	app.delete_button.config(command=lambda: delete_item(app=app, mode="person", item_id=app.people_tree.selection()[0]))
	app.delete_button.grid(row=0, column=1, sticky="n")

	app.edit_button = ttk.Button(app.buttons_frame, text="\u270E  Edytuj")
	app.edit_button.config(command=lambda: edit_person_window(app=app, root=app.root, person_id=app.people_tree.selection()[0]))
	app.edit_button.grid(row=0, column=3, sticky="n")

	app.share_button = ttk.Button(app.buttons_frame, text="\u2398  Udostępnij")
	app.share_button.config(command=lambda: export_vcard(app=app, person_id=app.people_tree.selection()[0]))
	app.share_button.grid(row=0, column=5, sticky="n")

	for col in (0, 2, 4, 6):
		app.buttons_frame.columnconfigure(col, weight=1)


# ========================================
# eksport wizytówki
# ========================================
def export_vcard(app, person_id):
	person = app.db.person_select(person_id)
	if not person:
		return
	
	first = person["first_name"] or ""
	last = person["last_name"] or ""

	full_name = f"{first} {last}".strip()

	vcard = f"""BEGIN:VCARD
VERSION:3.0
FN:{full_name}
N:{last};{first};;;
TEL:{person['phone_number'] or ''}
EMAIL:{person['email_address'] or ''}
BDAY:{person['birthday'] or ''}
END:VCARD
"""


	downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")

	default_name = f"{full_name}".replace(" ", "_") + ".vcf"

	file_path = filedialog.asksaveasfilename(
		initialdir=downloads_path,
		initialfile=default_name,
		defaultextension=".vcf",
		filetypes=[("vCard", "*.vcf")]
	)

	if not file_path:
		return

	with open(file_path, "w", encoding="UTF-8") as file:
		file.write(vcard)

	messagebox.showinfo(parent=app.root, title="Eksport wizytówki", message="Udostępniona wizytówka została wyeksportowana do pliku.")