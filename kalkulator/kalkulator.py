from tkinter import *

### logika

displayed = ""

def press(key):
	global displayed
    
	if key == "C":
		displayed = ""
	elif key == "=":
		try:
			displayed = str(eval(displayed))
		except:
			displayed = "Error"
	else:
		displayed = displayed + str(key)

	update_display()


def update_display():
	display.config(state=NORMAL)
	display.delete(0, END)
	display.insert(0, displayed)
	display.config(state='readonly')
      
### okno

root = Tk()
root.title("Kalkulator")
root.geometry("200x270")
root.minsize(200, 270)
root.maxsize(200, 270)
root.config(padx=0, pady=0)

display = Entry(root, bd=3, relief=SUNKEN, font=('Monospaced', 14), justify=RIGHT, state='readonly')
display.grid(row=0, column=0, columnspan=4, sticky=NSEW)


buttons = ['C', '(', ')', '/',
		   '7', '8', '9', '*',
		   '4', '5', '6', '-',
		   '1', '2', '3', '+',
		   '.', '0', '=']

# tworzenie przycisków
for index, text in enumerate(buttons):
	colspan = 2 if text == "=" else 1
	btn = Button(root, 
				 bd=0, 
				 relief=RAISED, 
				 font=('Monospaced', 15, 'bold'), 
				 text=text, 
				 command=lambda t=text: press(t)
				 )
	if text in "C/*-+=": 
		btn.config(fg="DarkOrange3")
	btn.grid(row=((index // 4) + 1), 
			 column=(index % 4),
			 columnspan=colspan,
			 sticky=NSEW)

for i in range(4):
    root.grid_columnconfigure(i, weight=1)

for i in range(6):
    root.grid_rowconfigure(i, weight=1)


### klawiatura

def key_event(event):
	key = event.char
	if key in "0123456789().+-*/":
		press(key)
		
root.bind("<Key>", key_event)
root.bind("<Return>", lambda e: press("="))
root.bind("<BackSpace>", lambda e: press("C"))


root.mainloop()