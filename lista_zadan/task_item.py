from tkinter import *
from tkinter import ttk

# tworzy element zadania na liście
class TaskItem(Frame):
	def __init__(self, parent, app, index, text, done):
		self.app = app

		super().__init__(parent)
		self.pack(fill=X, padx=(5, 10), ipady=3)

		self.done_var = BooleanVar(value=done)

		task_item_checkbox = Checkbutton(self, variable=self.done_var, offvalue=False, onvalue=True, command=lambda: self.app.task_done(index))
		task_item_checkbox.pack(side=LEFT)

		task_item_label = Label(self, text=text)
		task_item_label.config(justify=LEFT, anchor=W, wraplength=175)
		task_item_label.pack(side=LEFT, ipady=5)

		# zmiana statusu wykonania zadania po kliknięciu w tło lub label elementu listy
		self.bind("<Button-1>", lambda event: self.app.task_done(index))
		task_item_label.bind("<Button-1>", lambda event: self.app.task_done(index))

		# sprawdza jak nazywa się domyślny kolor w systemie
		try:
			self.winfo_rgb("SystemWindowText")
			text_color = "SystemWindowText"		# KOLOR DOMYŚLNY W WINDOWS
		except TclError:
			text_color = "systemTextColor"		# KOLOR DOMYŚLNY W MACOS

		# zmienia styl czcionki labela i zaznaczenie checkboxa wykonanego zadania
		if done:
			task_item_label.config(font=('Arial', 12, 'overstrike italic'), fg="gray")
			task_item_checkbox.select()
		else:
			task_item_label.config(font=('Arial', 12), fg=text_color)
			task_item_checkbox.deselect()

		buttons_frame = Frame(self)
		buttons_frame.pack(side=RIGHT, fill=BOTH, expand=True)
		buttons_frame.bind("<Button-1>", lambda event: self.app.task_done(index))

		self.task_item_delete = Button(buttons_frame, image=self.app.trash_icon, bd=3, relief=RAISED, command=lambda: self.app.task_delete(index))
		self.task_item_edit = Button(buttons_frame, image=self.app.pencil_icon, bd=3, relief=RAISED, command=lambda: self.app.task_rename(index, text))

		separator = ttk.Separator(parent, orient=HORIZONTAL)
		separator.pack(fill=X)

		# pojawianie/znikanie przycisków edit, delete przy najechaniu/zjechaniu z TaskItem



		def on_hover(event=None):
			self.task_item_delete.pack(side=RIGHT, ipadx=3, ipady=3)
			self.task_item_edit.pack(side=RIGHT, ipadx=3, ipady=3)

		def on_leave(event=None):
			self.task_item_delete.pack_forget()
			self.task_item_edit.pack_forget()

		self.bind("<Enter>", on_hover)
		self.bind("<Leave>", on_leave)
		task_item_label.bind("<Enter>", on_hover)
		task_item_checkbox.bind("<Enter>", on_hover)
		self.task_item_delete.bind("<Enter>", on_hover)
		self.task_item_edit.bind("<Leave>", on_leave)


	### Opcjonalnie: inna wersja hovera
	'''
		self.hover = False
		self.bind("<Enter>", self._set_hover_true)
		self.bind("<Leave>", self._set_hover_false)
		task_item_label.bind("<Enter>", self._set_hover_true)
		task_item_label.bind("<Leave>", self._set_hover_false)
		task_item_checkbox.bind("<Enter>", self._set_hover_true)
		task_item_checkbox.bind("<Leave>", self._set_hover_false)

		self._watch_buttons()

	def _set_hover_true(self, event=None):
		self.hover = True

	def _set_hover_false(self, event=None):
		self.hover = False

	def _watch_buttons(self):
		if self.hover:
			if not self.task_item_edit.winfo_ismapped():
				self.task_item_delete.pack(side=RIGHT, ipadx=3, ipady=3)
				self.task_item_edit.pack(side=RIGHT, ipadx=3, ipady=3)
		else:
			if self.task_item_edit.winfo_ismapped():
				self.task_item_delete.pack_forget()
				self.task_item_edit.pack_forget()

		self.after(10, self._watch_buttons)
	'''