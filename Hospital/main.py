import tkinter as tk
from gui import ORSchedulerGUI

if __name__ == "__main__":
    root = tk.Tk()
    app = ORSchedulerGUI(root)
    root.mainloop()