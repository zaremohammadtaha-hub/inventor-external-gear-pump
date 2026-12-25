"""Small helpers for Inventor UI automation (pywinauto, win32 backend)."""
import time, os
from pywinauto import Desktop
from pywinauto.keyboard import send_keys
import win32gui, win32con, win32api

WORK = r"<WORKSPACE>\work\gear_pump"


def desktop():
    return Desktop(backend="win32")


def find_window(title_sub, timeout=10.0, exact=False):
    end = time.time() + timeout
    while time.time() < end:
        for w in desktop().windows():
            try:
                t = w.window_text()
                if (t == title_sub if exact else title_sub.lower() in t.lower()):
                    return w
            except Exception:
                pass
        time.sleep(0.3)
    return None


def focus(hwnd):
    try:
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        win32gui.SetForegroundWindow(hwnd)
    except Exception as e:
        print("focus warn", e)
    time.sleep(0.3)


def shot(win, name):
    focus(win.handle)
    try:
        im = win.capture_as_image()
    except Exception as e:
        print("capture err", e)
        return None
    p = os.path.join(WORK, name)
    im.save(p)
    return p


def dump_children(win, depth=2, maxdepth=3):
    def walk(c, d):
        try:
            print("  " * d, c.class_name(), repr(c.window_text())[:60], c.control_id(),
                  "vis" if c.is_visible() else "hid", "en" if c.is_enabled() else "dis", c.rectangle())
        except Exception as e:
            print("  " * d, "ERR", str(e)[:40])
            return
        if d < maxdepth:
            try:
                for ch in c.children():
                    walk(ch, d + 1)
            except Exception:
                pass
    walk(win, 0)


def set_edit(edit, text):
    """Focus + select-all + type into an Inventor dialog edit (WM_SETTEXT often ignored)."""
    edit.click_input()
    time.sleep(0.1)
    send_keys("^a{BACKSPACE}")
    time.sleep(0.05)
    send_keys(text, with_spaces=True)
    time.sleep(0.15)
    send_keys("{TAB}")
    time.sleep(0.2)
