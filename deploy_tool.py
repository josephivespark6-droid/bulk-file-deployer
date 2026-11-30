import json
import os
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class BulkFileDeployApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bulk File Deployment Tool")
        self.root.geometry("600x730")

        self.selected_files = []
        self.config_path = os.path.abspath("profiles.json")
        self.dest_template = ""
        self.date_format = "%d-%m-%Y"
        self.profiles = {}

        # --- 1. External Config Selection Section ---
        config_frame = tk.LabelFrame(root, text=" 1. External Configuration (JSON) ", font=("Arial", 10, "bold"))
        config_frame.pack(fill="x", padx=15, pady=(10, 5))

        cfg_row = tk.Frame(config_frame)
        cfg_row.pack(fill="x", padx=10, pady=6)

        self.config_label = tk.Label(cfg_row, text="No config loaded", fg="#d32f2f", anchor="w")
        self.config_label.pack(side=tk.LEFT, fill="x", expand=True)

        tk.Button(cfg_row, text="Load Config...", command=self.browse_config).pack(side=tk.RIGHT, padx=(5, 0))
        tk.Button(cfg_row, text="Reload", command=self.reload_config).pack(side=tk.RIGHT)

        # --- 2. File Selection Section ---
        file_frame = tk.LabelFrame(root, text=" 2. Select Files to Deploy ", font=("Arial", 10, "bold"))
        file_frame.pack(fill="x", padx=15, pady=5)

        btn_row = tk.Frame(file_frame)
        btn_row.pack(fill="x", padx=10, pady=5)

        self.select_files_btn = tk.Button(
            btn_row, text="Browse Files...", command=self.browse_files,
            bg="#2196F3", fg="white", font=("Arial", 9, "bold")
        )
        self.select_files_btn.pack(side=tk.LEFT)

        tk.Button(btn_row, text="Clear Files", command=self.clear_files).pack(side=tk.LEFT, padx=8)

        self.file_listbox = tk.Listbox(file_frame, height=4, width=65)
        self.file_listbox.pack(padx=10, pady=5, fill="x")

        # --- 3. Profile Selection Section ---
        profile_frame = tk.LabelFrame(root, text=" 3. Select Target Profile ", font=("Arial", 10, "bold"))
        profile_frame.pack(fill="x", padx=15, pady=5)

        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(
            profile_frame,
            textvariable=self.profile_var,
            values=[],
            state="readonly",
            width=50
        )
        self.profile_combo.pack(padx=10, pady=8, anchor="w")
        self.profile_combo.bind("<<ComboboxSelected>>", self.on_profile_change)

        # --- 4. Scrollable Target Checkboxes ---
        target_frame = tk.LabelFrame(root, text=" 4. Select Destinations ", font=("Arial", 10, "bold"))
        target_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.canvas = tk.Canvas(target_frame, background="#ffffff", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(target_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, background="#ffffff")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        self.scrollbar.pack(side="right", fill="y")

        self.target_vars = {}

        btn_sub_frame = tk.Frame(root)
        btn_sub_frame.pack(fill="x", padx=15, pady=5)

        tk.Button(btn_sub_frame, text="Select All", command=self.select_all).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_sub_frame, text="Deselect All", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        # --- 5. Run Deployment Button ---
        self.run_btn = tk.Button(
            root, text="Deploy Files to Selected Targets",
            bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
            command=self.run_deployment
        )
        self.run_btn.pack(pady=12, ipadx=15, ipady=5)

        # Automatically load profiles.json if present next to the app/exe
        if os.path.exists(self.config_path):
            self.load_config(self.config_path)
        else:
            messagebox.showwarning(
                "External Config Required",
                "No 'profiles.json' found in the application folder.\n"
                "Click 'Load Config...' to select your JSON profile file."
            )

    def browse_config(self):
        filepath = filedialog.askopenfilename(
            title="Select Profile Configuration JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if filepath:
            self.config_path = filepath
            self.load_config(self.config_path)

    def reload_config(self):
        if not os.path.exists(self.config_path):
            messagebox.showwarning(
                "File Not Found",
                f"Cannot find:\n{self.config_path}\n\nUse 'Load Config...' to select a JSON file."
            )
            return
        self.load_config(self.config_path)

    def load_config(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            if "destination_template" not in data or "profiles" not in data:
                raise ValueError("JSON must contain 'destination_template' and 'profiles' keys.")

            self.dest_template = data["destination_template"]
            self.date_format = data.get("date_format", "%d-%m-%Y")
            self.profiles = data["profiles"]

            self.config_label.config(text=f"Loaded: {os.path.basename(filepath)}", fg="#2e7d32")

            profile_names = list(self.profiles.keys())
            self.profile_combo["values"] = profile_names
            if profile_names:
                self.profile_combo.current(0)
                self.on_profile_change()
            else:
                self.clear_checkboxes()

        except Exception as e:
            self.config_label.config(text="Invalid or missing config", fg="#d32f2f")
            messagebox.showerror("Configuration Error", f"Failed to load '{os.path.basename(filepath)}':\n{e}")

    def clear_checkboxes(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.target_vars.clear()

    def on_profile_change(self, event=None):
        selected_profile = self.profile_var.get()
        target_ids = self.profiles.get(selected_profile, [])
        self.clear_checkboxes()

        for target_id in target_ids:
            var = tk.BooleanVar(value=True)
            self.target_vars[target_id] = var
            chk = tk.Checkbutton(
                self.scrollable_frame,
                text=f"{target_id}",
                variable=var,
                background="#ffffff",
                anchor="w"
            )
            chk.pack(anchor="w", padx=10, pady=2, fill="x")

        self.canvas.yview_moveto(0)

    def browse_files(self):
        filenames = filedialog.askopenfilenames(title="Select Files to Deploy")
        if filenames:
            self.selected_files = list(filenames)
            self.file_listbox.delete(0, tk.END)
            for f in self.selected_files:
                self.file_listbox.insert(tk.END, os.path.basename(f))

    def clear_files(self):
        self.selected_files = []
        self.file_listbox.delete(0, tk.END)

    def select_all(self):
        for var in self.target_vars.values():
            var.set(True)

    def deselect_all(self):
        for var in self.target_vars.values():
            var.set(False)

    def run_deployment(self):
        if not self.dest_template or not self.profiles:
            messagebox.showwarning("No Configuration Loaded", "Please load a valid external JSON configuration file first.")
            return

        if not self.selected_files:
            messagebox.showwarning("Missing Files", "Please select at least one file to deploy.")
            return

        selected_targets = [target_id for target_id, var in self.target_vars.items() if var.get()]
        if not selected_targets:
            messagebox.showwarning("No Destinations Selected", "Please select at least one destination.")
            return

        date_str = datetime.now().strftime(self.date_format)
        total_operations = len(self.selected_files) * len(selected_targets)
        success_count = 0
        failed_targets = []

        for file_path in self.selected_files:
            for target_id in selected_targets:
                dest_dir = self.dest_template.format(id=target_id, date=date_str)

                try:
                    os.makedirs(dest_dir, exist_ok=True)
                    shutil.copy2(file_path, dest_dir)
                    success_count += 1
                except Exception as err:
                    failed_targets.append(f"{target_id} ({dest_dir}): {err}")

        if failed_targets:
            error_msg = (
                f"Completed {success_count}/{total_operations} file copies.\n\n"
                f"Errors (showing up to 5):\n" + "\n".join(failed_targets[:5])
            )
            messagebox.showwarning("Completed with Errors", error_msg)
        else:
            messagebox.showinfo(
                "Deployment Complete",
                f"Successfully deployed {len(self.selected_files)} file(s) to {len(selected_targets)} destination(s)."
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = BulkFileDeployApp(root)
    root.mainloop()