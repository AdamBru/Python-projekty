import json
import os

FILENAME = "tasks.json"

class TaskManager:
	# tworzenie pliku (ze strukturą JSON) jeśli nie istnieje przy inicjacji obiektu TaskManager
	def __init__(self):
		if not os.path.exists(FILENAME):
			with open(FILENAME, "w") as file:
				json.dump({"tasks": []}, file, indent=2)

	# funkcja odczytu pliku
	def read_file(self):
		with open(FILENAME, "r") as file:
			return json.load(file)['tasks']

	# funkcja zapisu do pliku
	def save_file(self, tasks_list):
		with open(FILENAME, "w") as file:
			json.dump({"tasks": tasks_list}, file, indent=2)

	# funkcja dodawania zadania
	def task_add(self, name):
		tasks_list = self.read_file()
		tasks_list.append({"name": name, "done": False})
		self.save_file(tasks_list)


	# funkcja ukończenia zadania
	def task_done(self, index):
		tasks_list = self.read_file()
		task = tasks_list[index]
		task["done"] = not task["done"]  # ustawia status na przeciwny do tego, który jest teraz
		self.save_file(tasks_list)

	# funkcja zmiany nazwy zadania
	def task_rename(self, index, new_name):
		tasks_list = self.read_file()
		tasks_list[index]["name"] = new_name
		self.save_file(tasks_list)

	# funkcja usuwania zadania
	def task_delete(self, index):
		tasks_list = self.read_file()
		tasks_list.pop(index)
		self.save_file(tasks_list)
