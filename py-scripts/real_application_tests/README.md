# flake8: noqa
# Zoom, MS Teams, YouTube Video Streaming, and Real Browser Automation

## Objective
This project aims to automate Zoom call tests, MS Teams call tests, YouTube video streaming tests, and Real Browser tests across multiple laptops, collect network performance statistics, and store the data in a CSV file. Additionally, automated graphs will be generated using the collected data.

## Hardware Requirements

| Device         | Supported Version         |
|---------------|--------------------------|
| LANforge Unit | f36                      |
| Linux Laptop  | Ubuntu 22.04 and above |
| Windows Laptop | Windows 10 and above    |
| MacBook       | v14 and above        |


---

# Zoom Call Automation Test

## Overview of Scripts

| Script                 | Description |
|------------------------|-------------|
| `gen_cxprofile.py`     | Base file for creating and managing generic cross-connections. |
| `DeviceConfig.py`      | Configures devices to a specific SSID. |
| `lf_interop_zoom.py`   | Main script for handling generic cross-connections, monitoring tests, generating reports, and creating a Flask server. |
| `zoom_host.py`         | Python Playwright script that launches a browser and creates a Zoom meeting. |
| `zoom_client.py`       | Python Playwright script that joins the Zoom meeting created by the host. |
| `ctzoom.bash`          | Bash script for pre-cleanup, post-cleanup, and triggering Zoom scripts on Linux and macOS. |
| `zoom.bat`             | Batch script for triggering Zoom scripts on Windows. |

## Script Files and Their Placement

| Device      | Path                                               | Files |
|------------|---------------------------------------------------|-------|
| Lanforge   | `/home/lanforge/lanforge-scripts/py-json`        | `gen_cxprofile.py` |
| Lanforge   | `/home/lanforge/lanforge-scripts/py-scripts/`     | `DeviceConfig.py` |
| Lanforge   | `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/zoom_automation/` | `lf_interop_zoom.py` |
| Windows    | `C:\Program Files (x86)\LANforge-Server\local\real_application_test\zoom_automation` | `zoom_host.py`, `zoom_client.py`, `zoom.bat` |
| Linux      | `/home/lanforge/local/real_application_test/zoom_automation` | `zoom_host.py`, `zoom_client.py`, `ctzoom.bash` |
| MacOS      | `/Users/lanforge/local/real_application_test/zoom_automation` | `zoom_host.py`, `zoom_client.py`, `ctzoom.bash` |


## Prerequisites
- Cluster all laptops to LANforge.
- Ensure real clients access the internet only via the wireless interface by disabling the Ethernet interface.
- Ensure files are placed in the respective paths as per the table above.
- Install Python (>=3.10.x), Playwright (1.65.2) and Selenium (>4.17.x).
- Disable public and private firewalls on Windows laptops.
- Set up the client dependencies (the `ratvenv` virtual environment with Playwright 1.65.2 and Chromium) before running the tests. Use `client_setup.py` from the `real_application_test` repository, or follow the manual installation steps in that repository's README.

## Additional Packages for Linux Laptops

**Linux Devices:**
```bash
sudo apt update
sudo apt install python3 python3-venv libatomic1
```
Playwright 1.65.2 needs `libatomic1` before its CLI can start.


## Running the Zoom Automation Test
Navigate to `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/zoom_automation/` and execute the script:

```bash
python3 lf_interop_zoom.py --duration 1 --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123" --participants 3 --audio --video --resources 1.400,1.200 --zoom_host 1.95 --server_ip 192.168.214.123
```

---

# MS Teams Call Automation Test

## Overview of Scripts

| Script                | Description |
|-----------------------|-------------|
| `lf_interop_teams.py` | Main script for creating cross-connections, monitoring the test, generating reports, and creating a Flask server. |
| `teams_host.py`       | Python Playwright script that launches a browser and creates a Teams meeting. |
| `teams_client.py`     | Python Playwright script that joins the Teams meeting created by the host. |
| `teams_base.py`       | Shared Playwright code for the Teams host and client. |
| `common/base.py`      | Shared checks (Python, Playwright and OS versions) that run before the Teams scripts start. |
| `ctteams.bash`        | Bash script for pre-cleanup, post-cleanup, and triggering Teams scripts on Linux and macOS. |
| `teams.bat`           | Batch script for triggering Teams scripts on Windows. |

## Script Files and Their Placement

| Device    | Path | Files |
|-----------|------|-------|
| Lanforge  | `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/teams_automation/` | `lf_interop_teams.py` |
| Windows   | `C:\Program Files (x86)\LANforge-Server\local\real_application_test\teams_automation` | `teams_host.py`, `teams_client.py`, `teams_base.py`, `teams.bat` |
| Linux     | `/home/lanforge/local/real_application_test/teams_automation` | `teams_host.py`, `teams_client.py`, `teams_base.py`, `ctteams.bash` |
| MacOS     | `/Users/lanforge/local/real_application_test/teams_automation` | `teams_host.py`, `teams_client.py`, `teams_base.py`, `ctteams.bash` |

`common/__init__.py` and `common/base.py` go in the `common` folder next to `teams_automation` (for example `/home/lanforge/local/real_application_test/common` on Linux).

## Running the Teams Automation Test
Navigate to `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/teams_automation/` and execute the script:

```bash
python3 lf_interop_teams.py --mgr 192.168.204.75 --upstream_port 1.1.eth1 --duration 1 --audio --video --resources 1.95,1.400,1.300
```

---

# YouTube Video Streaming Test

## Overview of Scripts

| Script              | Description |
|---------------------|-------------|
| `lf_interop_youtube.py` | Main script for creating cross-connections, monitoring the test, generating reports, and creating a Flask server. |
| `youtube.py`       | Selenium script that launches a browser, opens a YouTube video, sets resolution, and opens 'Stats for Nerds'. |
| `youtube_stream.bat` | Windows batch script for pre-cleanup, post-cleanup, and triggering `youtube.py`. |
| `ctyt.bash`       | Linux/macOS script for pre-cleanup, post-cleanup, and triggering `youtube.py`. |
| `adguard.zip`     | AdGuard extension (Manifest V3 build) used by `youtube.py`. It must be extracted into an `adguard` folder in the same directory. |

## Script Files and Their Placement

| Device          | Path                                      | Files |
|---------------|--------------------------------|-------|
| Lanforge       | `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/youtube/` | `lf_interop_youtube.py` |
| Windows        | `C:\Program Files (x86)\LANforge-Server\local\real_application_test\youtube` | `youtube.py`, `youtube_stream.bat`, `adguard.zip` |
| Linux         | `/home/lanforge/local/real_application_test/youtube` | `youtube.py`, `ctyt.bash`, `adguard.zip` |
| MacOS         | `/Users/lanforge/local/real_application_test/youtube` | `youtube.py`, `ctyt.bash`, `adguard.zip` |

## Running the YouTube Streaming Test
Navigate to `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/youtube/` and execute the script:

```bash
python3 lf_interop_youtube.py --mgr 192.168.214.219 --url "https://youtu.be/-SQop2bI8Eg" --duration 2 --res 1080p --flask_ip 192.168.214.131
```

---

# Real Browser Test

## Overview of Scripts

| Script              | Description |
|---------------------|-------------|
| `lf_interop_real_browser_test.py` | Main script for creating cross-connections, monitoring the test, generating reports, and creating a Flask server. |
| `real_browser.py`  | Python Selenium script for opening a browser and reloading a test URL. |
| `real_browser.bat` | Windows batch script for pre-cleanup, post-cleanup, and triggering `real_browser.py`. |
| `ctrb.bash`       | Linux/macOS script for pre-cleanup, post-cleanup, and triggering `real_browser.py`. |

## Running the Real Browser Test
Navigate to `/home/lanforge/lanforge-scripts/py-scripts/real_application_tests/real_browser/` and execute the script:
```bash
python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://mi.com" --duration 1m --debug --flask_ip 192.168.214.131 --server_ip 192.168.214.219 --device_list 1.23,1.95,1.375 --postcleanup
```

---


## Notes:
- **Set up the client dependencies (`ratvenv` with Playwright 1.65.2 and Chromium) on every client before executing any tests.** See the `real_application_test` repository README: *Automated Deployment with `client_setup.py`* or *Manual Dependency Installation (per device)*.
