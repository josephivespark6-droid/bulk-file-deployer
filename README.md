# Bulk File Deployment Tool v1.1.0

A lightweight desktop utility built with Python and Tkinter for deploying files or resource packages to multiple network destinations, user folders, or workstations simultaneously. Target groups and destination paths are managed through an external JSON configuration file, making it easy to switch between different rooms, teams, or device cohorts.

## Features

**v1.1.0:** Add multiple files in one selection or across multiple selections; duplicate paths are ignored.

* **Profile-Based Target Groups:** Define multiple device or user groups (e.g., *Computer Lab A*, *Staff Laptops*) in an external JSON file and switch between them via a dropdown menu.
* **Supports Names or Numbers:** Targets can be computer names (`lab-pc-01`), usernames (`user_alpha`), or numeric IDs (`10001`).
* **Granular Selection:** Destinations load pre-checked for fast deployment, with the option to uncheck specific targets or use **Select All / Deselect All** controls.
* **Custom Path & Date Templates:** Automatically builds target paths and dated subfolders using `{id}` and `{date}` placeholders.
* **Multiple File Deployment:** Add multiple files in one selection (use Ctrl or Shift in the file picker), or add more files in another pass. Duplicate paths are ignored.
* **External Config Picker & Live Reload:** Load a JSON config from any local or network location via **Load Config...**, or edit your file and click **Reload** to apply changes immediately.

## Prebuilt Downloads

GitHub releases provide ZIP packages for Windows, macOS, and Linux. Each package includes the application and `profiles.example.json`; rename the sample to `profiles.json` and place it beside the executable or `.app` bundle before launching.

---

## Requirements

* **Python 3.7 or higher** (includes `tkinter` by default on Windows and macOS; on some Linux distributions, install via `sudo apt-get install python3-tk`).
*instal **darkdetect** `pip install darkdetect` for dark mode handling and application  
* Read/write permissions to the target destination directories.


---

## Installation

1. **Clone or download this repository:**
   ```bash
   git clone [https://github.com/josephives-park6-droid/bulk-file-deployer.git](https://github.com/josephivespark6-droid/bulk-file-deployer.git)
   cd bulk-file-deployer
