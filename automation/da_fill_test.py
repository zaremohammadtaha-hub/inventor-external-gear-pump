import sys, time, os
sys.path.insert(0, os.path.dirname(__file__))
import gp_ui
from pywinauto.keyboard import send_keys


def direct(win):
    inner = win.children()[2] if len(win.children()) > 2 else win
    return win.children()


def get_dlg(win):
    # top #32770 -> child Button 'Common' (custom) plus inner #32770; just search descendants by ctrl id
    return win


def find_ctrl(win, cid, cls=None, vis=None):
    out = []
    for c in win.descendants():
        try:
            if c.control_id() == cid and (cls is None or c.class_name() == cls):
                if vis is not None and c.is_visible() != vis:
                    continue
                out.append(c)
        except Exception:
            pass
    return out


def set_combo_text(win, cid, text):
    combos = find_ctrl(win, cid, 'ComboBox', True)
    if not combos:
        raise RuntimeError(f"combo {cid} not found")
    cb = combos[0]
    edits = [c for c in cb.children() if c.class_name() == 'Edit']
    e = edits[0]
    e.click_input()
    time.sleep(0.1)
    send_keys('{HOME}+{END}{DEL}')
    send_keys(text, with_spaces=True)
    send_keys('{TAB}')
    time.sleep(0.35)
    print('set combo', cid, '->', repr(cb.window_text()), '| edit', repr(e.window_text()))


def set_edit(win, cid, text):
    edits = find_ctrl(win, cid, 'Edit', True)
    if not edits:
        raise RuntimeError(f"edit {cid} not found")
    e = edits[0]
    e.click_input()
    time.sleep(0.1)
    send_keys('{HOME}+{END}{DEL}')
    send_keys(text, with_spaces=True)
    send_keys('{TAB}')
    time.sleep(0.35)
    print('set edit', cid, '->', repr(e.window_text()))


def click_btn(win, text, cid=None, cls='Button'):
    for b in win.descendants():
        try:
            if b.class_name() == cls and b.window_text() == text and (cid is None or b.control_id() == cid):
                b.click_input()
                time.sleep(0.4)
                return True
        except Exception:
            pass
    return False


if __name__ == '__main__':
    w = gp_ui.find_window('Spur Gears Component Generator')
    print('win', w.handle)
    set_combo_text(w, 1009, '1 ul')
    set_combo_text(w, 1012, '2.5 mm')
    set_edit(w, 1003, '14 ul')
    set_edit(w, 1004, '14 ul')
    set_edit(w, 1005, '25 mm')
    set_edit(w, 1006, '25 mm')
    print('after fill:')
    for cid in (1009, 1012, 1013, 1011, 1010, 1003, 1004, 1005, 1006):
        try:
            cs = find_ctrl(w, cid)
            print(cid, [c.window_text() for c in cs if c.is_visible()][:3])
        except Exception as e:
            print(cid, 'ERR', e)
    # click Calculate by name
    ok = click_btn(w, 'Calculate')
    print('clicked calc', ok)
    time.sleep(1.0)
    print('after calc:')
    for cid in (1009, 1012, 1013, 1011, 1010, 1003, 1004, 1005, 1006):
        try:
            cs = find_ctrl(w, cid)
            print(cid, [c.window_text() for c in cs if c.is_visible()][:3])
        except Exception as e:
            print(cid, 'ERR', e)
    print(gp_ui.shot(w, 'da_filled.png'))
