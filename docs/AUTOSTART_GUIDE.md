# Headless Auto-Start Guide (systemd User Service)

Because `caller.py` relies on **PipeWire** (`pactl`) and **Bluetooth**, it must run as a **`systemd` user service** rather than a root system service.

*(Note: During manual testing and demos, we keep this disabled and run `./scripts/run_booth.sh` manually.)*

---

## 1. Install the User Service

```bash
mkdir -p ~/.config/systemd/user
cp systemd/aibooth.service ~/.config/systemd/user/aibooth.service
```

Edit `~/.config/systemd/user/aibooth.service` if your Raspberry Pi username or repository path differs from `/home/fahhh/ai-coin-payphone`.

---

## 2. Enable Linger (Required for Boot Without SSH Login)

By default, Linux user services only start after you log in. Enable lingering for your user so the booth starts immediately on power-up:

```bash
sudo loginctl enable-linger "$USER"
```

---

## 3. Enable & Start the Service

```bash
systemctl --user daemon-reload
systemctl --user enable aibooth.service
systemctl --user start aibooth.service
```

Check status and stream live logs:

```bash
systemctl --user status aibooth.service
journalctl --user -u aibooth.service -f
```

---

## 4. Stop & Disable Auto-Boot (Back to Manual Testing)

If you want to work on the code or test manually via SSH without the background service holding GPIO pins:

```bash
systemctl --user stop aibooth.service
systemctl --user disable aibooth.service
```
