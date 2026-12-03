from datetime import datetime
import json
import os
import shutil
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import darkdetect

APP_VERSION = "1.1.0"

THEMES = {
    "Light": {
        "bg": "#F0F0F0",
        "surface": "#FFFFFF",
        "fg": "#111111",
        "btn_bg": "#E1E1E1",
        "btn_active": "#CCCCCC",
        "primary_bg": "#2196F3",
        "primary_active": "#1976D2",
        "success_bg": "#4CAF50",
        "success_active": "#388E3C",
        "select_bg": "#2196F3",
        "select_fg": "#FFFFFF",
        "success": "#2E7D32",
        "error": "#D32F2F",
    },
    "Dark": {
        "bg": "#1E1E1E",
        "surface": "#2D2D2D",
        "fg": "#F3F3F3",
        "btn_bg": "#3A3A3A",
        "btn_active": "#4D4D4D",
        "primary_bg": "#1976D2",
        "primary_active": "#1565C0",
        "success_bg": "#388E3C",
        "success_active": "#2E7D32",
        "select_bg": "#1976D2",
        "select_fg": "#FFFFFF",
        "success": "#66BB6A",
        "error": "#EF5350",
    },
}



class BulkFileDeployApp:

  def __init__(self, root):
    self.root = root
    self.root.title(f"Bulk File Deployment Tool v{APP_VERSION}")
    self.root.geometry("600x730")

    self.selected_files = []
    if getattr(sys, "frozen", False):
      app_dir = os.path.dirname(os.path.abspath(sys.executable))
      if sys.platform == "darwin":
        app_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(app_dir))
        )
    else:
      app_dir = os.path.dirname(os.path.abspath(__file__))
    self.config_path = os.path.join(app_dir, "profiles.json")
    self.dest_template = ""
    self.date_format = "%d-%m-%Y"
    self.profiles = {}
    self.config_valid = False
    self.custom_base_dir = ""

    # Detect initial system theme (cross-platform)
    current_os_theme = darkdetect.theme()
    self.current_theme = (
        current_os_theme if current_os_theme in THEMES else "Light"
    )
    self.style = ttk.Style(self.root)
    self.style.theme_use("clam")

    # --- 1. External Config Selection Section ---
    self.config_frame = tk.LabelFrame(
        root, text=" 1. External Configuration (JSON) ", font=("Arial", 10, "bold")
    )
    self.config_frame.pack(fill="x", padx=15, pady=(10, 5))

    self.cfg_row = tk.Frame(self.config_frame)
    self.cfg_row.pack(fill="x", padx=10, pady=6)

    self.config_label = tk.Label(
        self.cfg_row, text="No config loaded", anchor="w"
    )
    self.config_label.pack(side=tk.LEFT, fill="x", expand=True)

    self.load_cfg_btn = ttk.Button(
        self.cfg_row, text="Load Config...", command=self.browse_config
    )
    self.load_cfg_btn.pack(side=tk.RIGHT, padx=(5, 0))

    self.reload_cfg_btn = ttk.Button(
        self.cfg_row, text="Reload", command=self.reload_config
    )
    self.reload_cfg_btn.pack(side=tk.RIGHT)

    # --- 2. File Selection Section ---
    self.file_frame = tk.LabelFrame(
        root, text=" 2. Select Files to Deploy ", font=("Arial", 10, "bold")
    )
    self.file_frame.pack(fill="x", padx=15, pady=5)

    self.btn_row = tk.Frame(self.file_frame)
    self.btn_row.pack(fill="x", padx=10, pady=5)

    self.select_files_btn = ttk.Button(
        self.btn_row,
        text="Add Files...",
        command=self.browse_files,
        style="Primary.TButton",
    )
    self.select_files_btn.pack(side=tk.LEFT)

    self.clear_files_btn = ttk.Button(
        self.btn_row, text="Clear Files", command=self.clear_files
    )
    self.clear_files_btn.pack(side=tk.LEFT, padx=8)

    self.file_listbox = tk.Listbox(
        self.file_frame, height=4, width=65, borderwidth=1, relief="solid"
    )
    self.file_listbox.pack(padx=10, pady=5, fill="x")

    # --- 3. Profile Selection Section ---
    self.profile_frame = tk.LabelFrame(
        root, text=" 3. Select Target Profile ", font=("Arial", 10, "bold")
    )
    self.profile_frame.pack(fill="x", padx=15, pady=5)

    self.profile_var = tk.StringVar()
    self.profile_combo = ttk.Combobox(
        self.profile_frame,
        textvariable=self.profile_var,
        values=[],
        state="readonly",
        width=50,
    )
    self.profile_combo.pack(padx=10, pady=8, anchor="w")
    self.profile_combo.bind("<<ComboboxSelected>>", self.on_profile_change)

    # --- 4. Scrollable Target Checkboxes ---
    self.target_frame = tk.LabelFrame(
        root, text=" 4. Select Destinations ", font=("Arial", 10, "bold")
    )
    self.target_frame.pack(fill="both", expand=True, padx=15, pady=5)

    # Custom Base Folder Row
    self.dest_dir_row = tk.Frame(self.target_frame)
    self.dest_dir_row.pack(fill="x", padx=8, pady=(6, 2))

    self.dest_dir_label = tk.Label(
        self.dest_dir_row,
        text="Base Folder: Using JSON template",
        anchor="w",
    )
    self.dest_dir_label.pack(side=tk.LEFT, fill="x", expand=True)

    self.browse_dest_btn = ttk.Button(
        self.dest_dir_row,
        text="Choose Folder...",
        command=self.browse_dest_folder,
    )
    self.browse_dest_btn.pack(side=tk.RIGHT, padx=(5, 0))

    self.reset_dest_btn = ttk.Button(
        self.dest_dir_row,
        text="Reset",
        command=self.reset_dest_folder,
    )
    self.reset_dest_btn.pack(side=tk.RIGHT)

    self.canvas = tk.Canvas(self.target_frame, highlightthickness=0)
    self.scrollbar = ttk.Scrollbar(
        self.target_frame, orient="vertical", command=self.canvas.yview
    )
    self.scrollable_frame = tk.Frame(self.canvas)

    self.scrollable_frame.bind(
        "<Configure>",
        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
    )

    self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
    self.canvas.configure(yscrollcommand=self.scrollbar.set)

    self.canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
    self.scrollbar.pack(side="right", fill="y")

    self.target_vars = {}

    self.btn_sub_frame = tk.Frame(root)
    self.btn_sub_frame.pack(fill="x", padx=15, pady=5)

    self.select_all_btn = ttk.Button(
        self.btn_sub_frame, text="Select All", command=self.select_all
    )
    self.select_all_btn.pack(side=tk.LEFT, padx=5)

    self.deselect_all_btn = ttk.Button(
        self.btn_sub_frame, text="Deselect All", command=self.deselect_all
    )
    self.deselect_all_btn.pack(side=tk.LEFT, padx=5)

    # --- 5. Run Deployment Button ---
    self.run_btn = ttk.Button(
        root,
        text="Deploy Files to Selected Targets",
        command=self.run_deployment,
        style="Success.TButton",
    )
    self.run_btn.pack(pady=12)

    # Apply initial theme and start cross-platform polling
    self.apply_theme(self.current_theme)
    self.poll_os_theme()

    # Automatically load profiles.json if present next to the app/exe
    if os.path.exists(self.config_path):
      self.load_config(self.config_path)
    else:
      messagebox.showwarning(
          "External Config Required",
          "No 'profiles.json' found in the application folder.\nClick 'Load"
          " Config...' to select your JSON profile file.",
      )

  def poll_os_theme(self):
    detected = darkdetect.theme()
    theme = detected if detected in THEMES else "Light"
    if theme != self.current_theme:
      self.apply_theme(theme)
    self.root.after(1500, self.poll_os_theme)

  def apply_theme(self, theme_name):
    self.current_theme = theme_name
    t = THEMES[theme_name]

    self.root.configure(bg=t["bg"])

    for frame in (
        self.cfg_row,
        self.btn_row,
        self.dest_dir_row,
        self.btn_sub_frame,
    ):
      frame.configure(bg=t["bg"])

    for lframe in (
        self.config_frame,
        self.file_frame,
        self.profile_frame,
        self.target_frame,
    ):
      lframe.configure(bg=t["bg"], fg=t["fg"])

    # Cross-platform Buttons (ttk)
    self.style.configure(
        "TButton",
        background=t["btn_bg"],
        foreground=t["fg"],
        borderwidth=1,
        focusthickness=0,
        padding=(8, 4),
    )
    self.style.map(
        "TButton",
        background=[("active", t["btn_active"])],
        foreground=[("active", t["fg"])],
    )

    self.style.configure(
        "Primary.TButton",
        background=t["primary_bg"],
        foreground="#FFFFFF",
        font=("Arial", 9, "bold"),
        padding=(8, 4),
    )
    self.style.map(
        "Primary.TButton",
        background=[("active", t["primary_active"])],
        foreground=[("active", "#FFFFFF")],
    )

    self.style.configure(
        "Success.TButton",
        background=t["success_bg"],
        foreground="#FFFFFF",
        font=("Arial", 10, "bold"),
        padding=(15, 6),
    )
    self.style.map(
        "Success.TButton",
        background=[("active", t["success_active"])],
        foreground=[("active", "#FFFFFF")],
    )

    status_color = t["success"] if self.config_valid else t["error"]
    self.config_label.configure(bg=t["bg"], fg=status_color)
    status_color = t["success"] if self.config_valid else t["error"]
    self.config_label.configure(bg=t["bg"], fg=status_color)
    self.dest_dir_label.configure(bg=t["bg"], fg=t["fg"])

    self.file_listbox.configure(
        bg=t["surface"],
        fg=t["fg"],
        selectbackground=t["select_bg"],
        selectforeground=t["select_fg"],
    )

    self.canvas.configure(bg=t["surface"])
    self.scrollable_frame.configure(bg=t["surface"])
    for chk in self.scrollable_frame.winfo_children():
      if isinstance(chk, tk.Checkbutton):
        chk.configure(
            bg=t["surface"],
            fg=t["fg"],
            activebackground=t["surface"],
            activeforeground=t["fg"],
            selectcolor=t["surface"],
        )

    self.style.configure(
        "TCombobox",
        fieldbackground=t["surface"],
        background=t["btn_bg"],
        foreground=t["fg"],
        arrowcolor=t["fg"],
    )
    self.style.map(
        "TCombobox",
        fieldbackground=[("readonly", t["surface"])],
        foreground=[("readonly", t["fg"])],
        selectbackground=[("readonly", t["select_bg"])],
        selectforeground=[("readonly", t["select_fg"])],
    )
    self.root.option_add("*TCombobox*Listbox.background", t["surface"])
    self.root.option_add("*TCombobox*Listbox.foreground", t["fg"])
    self.root.option_add("*TCombobox*Listbox.selectBackground", t["select_bg"])
    self.root.option_add("*TCombobox*Listbox.selectForeground", t["select_fg"])

    self.style.configure(
        "Vertical.TScrollbar",
        background=t["btn_bg"],
        troughcolor=t["bg"],
        arrowcolor=t["fg"],
    )
  def browse_config(self):
      filepath = filedialog.askopenfilename(
      title="Select Profile Configuration JSON",
      filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
  )
      if filepath:
          self.config_path = filepath
          self.load_config(self.config_path)

  def reload_config(self):
    if not os.path.exists(self.config_path):
      messagebox.showwarning(
        "File Not Found",
        f"Cannot find:\n{self.config_path}\n\nUse 'Load Config...' to select"
        " a JSON file.",
    )
      return
    self.load_config(self.config_path)

  def load_config(self, filepath):
    t = THEMES[self.current_theme]
    try:
      with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

      if "destination_template" not in data or "profiles" not in data:
        raise ValueError(
            "JSON must contain 'destination_template' and 'profiles' keys."
        )

      self.dest_template = data["destination_template"]
      self.date_format = data.get("date_format", "%d-%m-%Y")
      self.profiles = data["profiles"]

      self.config_valid = True
      self.config_label.config(
          text=f"Loaded: {os.path.basename(filepath)}", fg=t["success"]
      )

      profile_names = list(self.profiles.keys())
      self.profile_combo["values"] = profile_names
      if profile_names:
        self.profile_combo.current(0)
        self.on_profile_change()
      else:
        self.clear_checkboxes()

    except Exception as e:
      self.config_valid = False
      self.config_label.config(
          text="Invalid or missing config", fg=t["error"]
      )
      messagebox.showerror(
          "Configuration Error",
          f"Failed to load '{os.path.basename(filepath)}':\n{e}",
      )

  def clear_checkboxes(self):
    for widget in self.scrollable_frame.winfo_children():
      widget.destroy()
    self.target_vars.clear()

  def on_profile_change(self, event=None):
    selected_profile = self.profile_var.get()
    target_ids = self.profiles.get(selected_profile, [])
    self.clear_checkboxes()

    t = THEMES[self.current_theme]
    for target_id in target_ids:
      var = tk.BooleanVar(value=True)
      self.target_vars[target_id] = var
      chk = tk.Checkbutton(
          self.scrollable_frame,
          text=f"{target_id}",
          variable=var,
          bg=t["surface"],
          fg=t["fg"],
          activebackground=t["surface"],
          activeforeground=t["fg"],
          selectcolor=t["surface"],
          anchor="w",
      )
      chk.pack(anchor="w", padx=10, pady=2, fill="x")

    self.canvas.yview_moveto(0)

  def browse_files(self):
    filenames = filedialog.askopenfilenames(title="Select Files to Deploy")
    if filenames:
      selected_paths = {
          os.path.normcase(os.path.abspath(filename))
          for filename in self.selected_files
      }
      for filename in filenames:
        normalized_path = os.path.normcase(os.path.abspath(filename))
        if normalized_path not in selected_paths:
          self.selected_files.append(filename)
          selected_paths.add(normalized_path)

      self.file_listbox.delete(0, tk.END)
      for f in self.selected_files:
        self.file_listbox.insert(tk.END, os.path.basename(f))

  def clear_files(self):
    self.selected_files = []
    self.file_listbox.delete(0, tk.END)

  def browse_dest_folder(self):
     folder = filedialog.askdirectory(title="Select Base Destination Folder")
     if folder:
      self.custom_base_dir = folder
      self.dest_dir_label.config(text=f"Base Folder: {folder}")

  def reset_dest_folder(self):
    self.custom_base_dir = ""
    self.dest_dir_label.config(text="Base Folder: Using JSON template")

  def select_all(self):
    for var in self.target_vars.values():
      var.set(True)

  def deselect_all(self):
    for var in self.target_vars.values():
      var.set(False)

  def run_deployment(self):
    if not self.dest_template or not self.profiles:
      messagebox.showwarning(
          "No Configuration Loaded",
          "Please load a valid external JSON configuration file first.",
      )
      return

    if not self.selected_files:
      messagebox.showwarning(
          "Missing Files", "Please select at least one file to deploy."
      )
      return

    selected_targets = [
        tid for tid, var in self.target_vars.items() if var.get()
    ]
    if not selected_targets:
      messagebox.showwarning(
          "No Targets Selected", "Please select at least one destination."
      )
      return

    current_date = datetime.now().strftime(self.date_format)
    errors = []

    for target_id in selected_targets:
      try:
        dest_dir = self.dest_template.format(
            target=target_id, date=current_date
        )
        os.makedirs(dest_dir, exist_ok=True)
        for src_file in self.selected_files:
          shutil.copy2(src_file, dest_dir)
      except Exception as e:
        errors.append(f"{target_id}: {e}")

    if errors:
      messagebox.showerror(
          "Deployment Completed with Errors", "\n".join(errors)
      )
    else:
      messagebox.showinfo(
          "Success",
          f"Deployed {len(self.selected_files)} file(s) to"
          f" {len(selected_targets)} target(s).",
      )


if __name__ == "__main__":
  root = tk.Tk()
  app = BulkFileDeployApp(root)
  root.mainloop()



