from tkinter import *
from tkinter import ttk, simpledialog, messagebox
from file_logic import TaskManager
from task_item import TaskItem

class ToDoApp:
	### metody klasy ToDoApp
	def reload_tasks_list(self):
		# czyszczenie listy
		list_widgets = self.tasks_list_frame.winfo_children()
		for widget in list_widgets:
			widget.destroy()
		# tworzenie listy
		tasks = self.tm.read_file()
		for index, task in enumerate(tasks):
			TaskItem(
				parent=self.tasks_list_frame, 
				app=self, 
				index=index, 
				text=task["name"], 
				done=task["done"]
			)

	def task_add(self):
		name = self.text_input.get().strip()
		if name: # <=> if name != ""  -  if name:  pusty string zwróciłby false i warunek by nie przeszedł
			self.root.focus_set()
			self.tm.task_add(name=name)
			self.text_input.delete(0, END)
			self.reload_tasks_list()

	def task_done(self, index):
		self.tm.task_done(index=index)
		self.reload_tasks_list()

	def task_delete(self, index):
		confirmation = messagebox.askokcancel(title="Usuwanie zadania", message="Czy na pewno chcesz usunąć to zadanie?")
		if confirmation:
			self.tm.task_delete(index=index)
			self.reload_tasks_list()

	def task_rename(self, index, name):
		while True:
			new_name = simpledialog.askstring("Edycja zadania", "", parent=self.root, initialvalue=name)
			if new_name is None:
				return
			
			new_name = new_name.strip()

			if new_name == "":
				messagebox.showwarning(title="", message="Nazwa zadania nie może być pusta.")
				continue

			self.tm.task_rename(index=index, new_name=new_name)
			self.reload_tasks_list()
			return

	### tworzenie okna przy stworzeniu instacji klasy ToDoApp
	def __init__(self):
		self.tm = TaskManager()

		# główne okno
		self.root = Tk()
		self.root.title("Lista zadań")
		self.root.iconphoto(True, PhotoImage(file="assets/appicon.png"))

		# rozmiar i pozycja okna
		window_width = 300
		window_height = 430

		screen_width = self.root.winfo_screenwidth()
		screen_height = self.root.winfo_screenheight()

		window_pos_x = (screen_width // 2) - (window_width // 2)
		window_pos_y = (screen_height // 2) - (window_height // 2)

		self.root.geometry(f"{window_width}x{window_height}+{window_pos_x}+{window_pos_y}")

		self.root.minsize(300, 300)
		self.root.maxsize(300, 0)

		# ikony
		self.trash_icon = PhotoImage(file="assets/icon_trash.png").subsample(20, 20)
		self.pencil_icon = PhotoImage(file="assets/icon_pencil.png").subsample(20, 20)

		### górna część interfejsu
		# ramka na przewijalny panel zadań
		self.top_frame = Frame(self.root)
		self.top_frame.pack(side=TOP, fill=BOTH, expand=True)

		# przewijalny panel zadań
		self.canvas = Canvas(self.top_frame, width=0)
		self.canvas.pack(side=LEFT, fill=BOTH, expand=True)

		self.scrollbar = Scrollbar(self.top_frame, orient=VERTICAL, command=self.canvas.yview)
		self.scrollbar.pack(side=RIGHT, fill=Y)
		self.canvas.config(yscrollcommand=self.scrollbar.set)

		self.tasks_list_frame = Frame(self.canvas)
		self.window_id = self.canvas.create_window((0, 0), window=self.tasks_list_frame, anchor=NW)
		self.tasks_list_frame.bind("<Configure>", lambda e: self.canvas.config(scrollregion=self.canvas.bbox("all")))

		def on_canvas_configure(event):
			self.canvas.itemconfig(self.window_id, width=event.width)
		self.canvas.bind("<Configure>", on_canvas_configure)

		### dolna część interfejsu
		# ramka na pole tekstowe i przycisk
		self.bottom_frame = Frame(self.root)
		self.bottom_frame.pack(side=BOTTOM, fill=X, expand=FALSE)

		# pole tekstowe
		self.text_input = Entry(self.bottom_frame)
		self.text_input.config(font=("Arial", 11), bd=3, relief=SUNKEN, highlightbackground="darkGray")
		self.text_input.pack(side=LEFT, fill=X, expand=True, ipadx=10, ipady=4)

		# przycisk Dodaj zadanie
		self.plus_icon = PhotoImage(file="assets/icon_plus.png").subsample(17, 17)
		self.add_button = Button(self.bottom_frame, image=self.plus_icon, command=self.task_add)
		self.add_button.config(bd=3, relief=RAISED, highlightbackground="darkGray")
		self.add_button.pack(side=RIGHT, ipadx=5, ipady=5)

		# enter powoduje dodanie zadania
		self.root.bind("<Return>", lambda event: self.task_add())

		# inicjacyjne wczytanie listy zadań
		self.reload_tasks_list()

	def run(self):
		self.root.mainloop()

# tworzy pierwszą (i jedyną) instancję aplikacji
app = ToDoApp()
app.run()