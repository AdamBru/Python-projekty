import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseConnection
from tools import *
from edit_window import *

class ContactsApp:

	def __init__(self, root:tk.Tk):
		self.db = DatabaseConnection()

		self.root = root
		self.root.title("Kontakty")
		self.root.iconphoto(True, tk.PhotoImage(file="appicon.png"))

		# --- rozmiar i pozycja okna ---
		window_width = 750
		window_height = 420

		screen_width = self.root.winfo_screenwidth()
		screen_height = self.root.winfo_screenheight()

		window_pos_x = (screen_width // 2) - (window_width // 2)
		window_pos_y = (screen_height // 2) - (window_height // 2)

		self.root.geometry(f"{window_width}x{window_height}+{window_pos_x}+{window_pos_y}")

		self.root.minsize(window_width, window_height)
		self.root.maxsize(window_width, window_width)

		# --- motyw aplikacji ---
		# Automatyczny wybór najlepszego motywu
		preferred = ["vista", "xpnative", "aqua", "clam", "alt", "default"]
		# preferred = ["default"]

		style = ttk.Style()
		themes = style.theme_names()

		for theme in preferred:
			if theme in themes:
				style.theme_use(theme)
				break


		# ========================================
		# PANELE APLIKACJI
		# - groups_panel - lista grup
		# - people_panel - lista osoób
		# - details_panel - szczegóły osoby
		# ========================================

		# --- konfiguracja grid ---
		self.root.grid_rowconfigure(0, weight=1)
		self.root.grid_columnconfigure(index=0, weight=0, minsize=200)
		self.root.grid_columnconfigure(index=2, weight=0, minsize=200)
		self.root.grid_columnconfigure(index=4, weight=1)
		
		self.groups_panel = ttk.Frame(self.root, width=200)
		self.groups_panel.grid(row=0, column=0, sticky="ns")
		self.groups_panel.grid_propagate(False)

		ttk.Separator(self.root, orient="vertical").grid(row=0, column=1, sticky="ns")
		
		self.people_panel = ttk.Frame(self.root, width=200)
		self.people_panel.grid(row=0, column=2, sticky="ns")
		self.people_panel.grid_propagate(False)

		ttk.Separator(self.root, orient="vertical").grid(row=0, column=3, sticky="ns")
		
		self.details_panel = ttk.Frame(self.root)
		self.details_panel.grid(row=0, column=4, sticky="nsew")
		

		# ========================================
		# PANEL: LISTA GRUP
		# ========================================

		self.style = ttk.Style()
		self.style.configure("Custom.Treeview", rowheight=35)
		self.style.configure("Custom.Treeview.Heading", font=(None, 11))
		
		self.groups_tree = ttk.Treeview(self.groups_panel, 
								  columns=("groups",), 
								  show="headings", 
								  selectmode="browse", 
								  style="Custom.Treeview"
								)
		self.groups_tree.heading("groups", text="Grupy")
		self.groups_tree.pack(fill="both", expand=True)

		self.groups_tree_scroll = ttk.Scrollbar(self.groups_panel, orient="vertical", command=self.groups_tree.yview)
		# self.groups_tree_scroll.pack(fill="y")
		self.groups_tree.config(yscrollcommand=self.groups_tree_scroll.set)

		# --- przycisk 'Nowa grupa' ---
		self.new_group_button = ttk.Button(self.groups_panel, text="+  Nowa grupa")
		self.new_group_button.config(command=lambda: edit_group_window(app=self, root=root))
		self.new_group_button.pack(fill="x")

		# --- wybranie grupy z listy renderuje liste osób w tej grupie ---
		self.groups_tree.bind("<<TreeviewSelect>>", lambda event: (
														load_people_list(app=self, group_id=self.groups_tree.selection()[0]),
														self.search_bar.delete(0, "end"),
														self.search_bar._add_placeholder(None)
													)
												)
		

		# ========================================
		# PANEL: LISTA OSÓB
		# ========================================
		
		self.people_tree = ttk.Treeview(self.people_panel, 
								  columns=("people",), 
								  show="headings", 
								  selectmode="browse", 
								  style="Custom.Treeview"
								)
		self.people_tree.heading("people", text="Osoby")
		self.people_tree.pack(fill="both", expand=True)

		self.people_tree_scroll = ttk.Scrollbar(self.people_panel, orient="vertical", command=self.people_tree.yview)
		# self.people_tree_scroll.pack(fill="y")
		self.people_tree.config(yscrollcommand=self.people_tree_scroll.set)

		# --- przycisk 'Nowy kontakt' ---
		self.new_person_button = ttk.Button(self.people_panel, text="+  Nowy kontakt")
		self.new_person_button.config(command=lambda: edit_person_window(app=self, root=root))
		self.new_person_button.pack(fill="x")


		# ========================================
		# PANEL: SZCZEGÓŁY OSOBY
		# ========================================
		
		# --- pasek wyszukiwania osób ---
		self.search_bar_frame = ttk.Frame(self.details_panel)
		self.search_bar_frame.pack(fill="x")
		self.search_bar_frame.columnconfigure(0, weight=1)
		self.search_bar_frame.columnconfigure(1, weight=0)

		style.configure("Placeholder.TEntry", foreground="#cccccc")
		self.search_bar = PlaceholderEntry(self.search_bar_frame, "Wyszukaj osobę...")
		self.search_bar.grid(row=0, column=0, sticky="nswe")
		self.search_bar.bind("<KeyRelease>", lambda event: load_people_list(app=self, search_string=self.search_bar.get()))

		self.search_bar_clear = ttk.Button(self.search_bar_frame, text="×", width=2)
		self.search_bar_clear.config(command=lambda: clear_search(app=self))
		self.search_bar_clear.grid(row=0, column=1)

		ttk.Separator(self.search_bar_frame, orient="horizontal").grid(columnspan=2, row=1, column=0, sticky="we")

		# --- ramka, w której renderowane są szczegóły osoby ---
		self.details_panel_frame = ttk.Frame(self.details_panel)
		self.details_panel_frame.pack(expand=True, fill="both", anchor="n")
		self.details_panel_frame.columnconfigure(0, weight=0)
		self.details_panel_frame.columnconfigure(1, weight=1)

		# --- wybranie osoby z listy renderuje jej dane ---
		self.people_tree.bind("<<TreeviewSelect>>", lambda event: load_details_panel(app=self))


		# --- początkowe wywołanie wczytywania listy osób ---
		load_groups_list(app=self)

		# --- początkowe wywołanie wczytywania listy osób ---
		load_people_list(app=self)

		# --- naprawia placeholder wyszukiwania przy starcie ---
		self.root.after(0, self.search_bar.focus_set)
		self.root.after(30, self.root.focus_set)
			

		# ========================================
		# MENU POD PRAWYM PRZYCISKIEM MYSZY
		# ========================================

		# --- elementy menu pod prawym przyciskiem na liście grup ---
		self.groups_rmb_menu = tk.Menu(self.root, tearoff=False)
		self.groups_rmb_menu.add_command(
			label="Zmień nazwę", 
			command=lambda: edit_group_window(
				app=self, 
				root=self.root, 
				group_id=self.groups_tree.selection()[0], 
				initialvalue=self.groups_tree.item(
					self.groups_tree.selection()[0]
				)["values"][0]
			)
		)
		self.groups_rmb_menu.add_command(
			label="Usuń", 
			command=lambda: delete_item(
				app=self, mode="group", 
				item_id=self.groups_tree.selection()[0]
			)
		)

		self.groups_tree.bind("<Button-3>", lambda event: self.on_rmb_click(event=event, mode="groups"))

		# --- elementy menu pod prawym przyciskiem na liście osób ---
		self.people_rmb_menu = tk.Menu(self.root, tearoff=False)
		self.people_rmb_menu.add_command(
			label="Edytuj", 
			command=lambda: edit_person_window(
				app=self, 
				root=self.root, 
				person_id=self.people_tree.selection()[0]
			)
		)
		self.people_rmb_menu.add_command(
			label="Usuń", 
			command=lambda: delete_item(
				app=self, mode="person", 
				item_id=self.people_tree.selection()[0]
			)
		)

		self.people_tree.bind("<Button-3>", lambda event: self.on_rmb_click(event=event, mode="people"))


	# -------- end __init__ --------


	# --- obsługa zdarzenia prawy przycisk myszy ---
	def on_rmb_click(self, event, mode):
		if mode == "groups":
			group_id =  self.groups_tree.identify_row(event.y)

			if not group_id:
				return
			
			if group_id == 0:
				return
			
			self.groups_tree.selection_set(group_id)
			self.groups_tree.focus(group_id)

			try:
				self.groups_rmb_menu.tk_popup(event.x_root, event.y_root)
			finally:
				self.groups_rmb_menu.grab_release()

		elif mode == "people": 
			person_id =  self.people_tree.identify_row(event.y)

			if not person_id:
				return
			
			self.people_tree.selection_set(person_id)
			self.people_tree.focus(person_id)

			try:
				self.people_rmb_menu.tk_popup(event.x_root, event.y_root)
			finally:
				self.people_rmb_menu.grab_release()


# ========================================


def main():
	root = tk.Tk()
	app = ContactsApp(root)
	root.mainloop()

if __name__ == "__main__":
	main()