# DEVLOG

## 2026-10-03 — Week 1: Choosing the data collection machine
**Done:** Checked the specs of an old laptop to use as a dedicated data collection machine: ASUS VivoBook S15 X530UN, Intel Core i7, 8 GB RAM, 64-bit processor, UEFI boot, 256 GB SSD (plus a 1 TB hard drive).
**Issues:** None.
**Learned:** Ubuntu requires a 64-bit processor and enough RAM and disk space; this laptop meets all requirements comfortably.
**Next:** Install Ubuntu.

## 2026-10-04 — Week 1: Turning the laptop into a server
**Done:** Created a bootable USB drive and replaced Windows with Ubuntu 26.04 LTS. Disabled sleep, including when the lid is closed, so the laptop can run continuously. Installed an SSH server and controlled the laptop remotely from my main computer.
**Issues:**
- The laptop has two internal drives; installed Ubuntu on the SSD, which is faster and more reliable for a machine that is always on.
- The first reboot was blocked by the desktop session; forcing the reboot solved it.
- The laptop's local IP address is assigned by the router and may change, so it has to be checked again before connecting.
**Learned:** A computer can work as a server without a screen: commands typed on the main computer run on the laptop, even with its lid closed.
**Next:** Set up Git and GitHub.

## 2026-10-05 — Week 1: Git and GitHub on both machines
**Done:** Created the private GitHub repository, set up one SSH key per machine, cloned the repository on both computers and pushed a first commit from the data collection machine.
**Issues:**
- The school Wi-Fi required specific authentication settings on Linux.
- The school network blocks connections between devices, so the two computers cannot reach each other there; each one talks to GitHub directly instead.
**Learned:** How the add / commit / push cycle works, and how to browse the commit history. I use Git Bash on Windows so that both machines understand the same commands: one command language for the whole project.
**Next:** Create the devlog, sync work between the two machines and practice resolving a merge conflict.