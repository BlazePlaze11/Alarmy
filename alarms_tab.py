from datetime import datetime
import flet as ft
from logic import parse_12h

PURPLE = "#8B5CF6"
BLUE = "#3B82F6"
CARD_BG = "#1E1E22"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

def format_when(al):
    if al.get("mode") == "Date":
        return f"Yearly on {al['date'][5:]}" if al.get("yearly") else f"Once on {al['date']}"
    d = al.get("days", DAYS)
    if len(d) == 7:
        return "Every day"
    if d == ["Mon", "Tue", "Wed", "Thu", "Fri"]:
        return "Weekdays"
    if d == ["Sat", "Sun"]:
        return "Weekends"
    return ", ".join(d)

def build_alarms_tab(page, normal_alarms):
    normal_list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
    edit_state = {"target": None}

    empty_msg = ft.Container(
        expand=True, alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8,
            controls=[
                ft.Icon(ft.Icons.ALARM_OFF_ROUNDED, size=48, color="#4A4A52"),
                ft.Text("No alarms set", size=18, weight=ft.FontWeight.W_600, color="#9E9EA9"),
                ft.Text("Tap + below to create your first alarm", size=13, color="#6E6E7A"),
            ],
        ),
    )

    t_in = ft.TextField(label="Time (HH:MM)", value="07:30", width=130, border_radius=12)
    ap_in = ft.Dropdown(label="AM/PM", value="AM", width=100, border_radius=12, options=[ft.dropdown.Option("AM"), ft.dropdown.Option("PM")])
    lbl_in = ft.TextField(label="Label", hint_text="Wake up / Birthday", border_radius=12)
    date_in = ft.TextField(label="Date (YYYY-MM-DD)", value=datetime.now().strftime("%Y-%m-%d"), width=175, border_radius=12)
    yearly_chk = ft.Checkbox(label="Repeat every year", value=False, active_color=PURPLE)

    selected_days = set(DAYS)
    day_btns = {}

    def sync_day_colors():
        for d in DAYS:
            day_btns[d].bgcolor = PURPLE if d in selected_days else "#2C2C32"

    def toggle_day(e, d):
        if d in selected_days and len(selected_days) > 1:
            selected_days.remove(d)
        else:
            selected_days.add(d)
        sync_day_colors()
        page.update()

    for d in DAYS:
        day_btns[d] = ft.Container(
            content=ft.Text(d[0], size=12, weight=ft.FontWeight.BOLD, color="white"),
            width=34, height=34, border_radius=17, bgcolor=PURPLE, alignment=ft.Alignment.CENTER,
            on_click=lambda e, day=d: toggle_day(e, day),
        )

    days_row = ft.Row(spacing=6, controls=list(day_btns.values()))
    date_col = ft.Column(visible=False, spacing=6, controls=[date_in, yearly_chk])

    def sync_when_visibility(mode_val):
        is_date = mode_val == "Date"
        days_row.visible = not is_date
        date_col.visible = is_date

    when_mode = ft.Dropdown(
        label="When", value="Days", width=150, border_radius=12,
        options=[ft.dropdown.Option("Days"), ft.dropdown.Option("Date")],
        on_select=lambda e: (sync_when_visibility(e.control.value), page.update()),
    )

    dlg_title = ft.Text("New Alarm", weight=ft.FontWeight.BOLD)

    def open_dialog(al=None):
        edit_state["target"] = al
        if al is None:
            dlg_title.value = "New Alarm"
            t_in.value, ap_in.value, lbl_in.value = "07:30", "AM", ""
            when_mode.value = "Days"
            selected_days.clear()
            selected_days.update(DAYS)
            date_in.value = datetime.now().strftime("%Y-%m-%d")
            yearly_chk.value = False
        else:
            dlg_title.value = "Edit Alarm"
            t_part, ap_part = al["time"].split(" ")
            t_in.value, ap_in.value = t_part, ap_part
            lbl_in.value = al.get("label", "")
            when_mode.value = al.get("mode", "Days")
            selected_days.clear()
            selected_days.update(al.get("days", DAYS))
            date_in.value = al.get("date", datetime.now().strftime("%Y-%m-%d"))
            yearly_chk.value = al.get("yearly", False)
        sync_day_colors()
        sync_when_visibility(when_mode.value)
        dlg.open = True
        page.update()

    def refresh():
        normal_list.controls.clear()
        if not normal_alarms:
            normal_list.controls.append(empty_msg)
            return
        for al in normal_alarms:
            t_part, ap_part = al["time"].split(" ")
            normal_list.controls.append(
                ft.Container(
                    bgcolor=CARD_BG, border_radius=22, padding=ft.Padding.symmetric(horizontal=18, vertical=14),
                    border=ft.Border.all(1, "#2C2C32"),
                    on_click=lambda e, x=al: open_dialog(x),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(spacing=4, expand=True, controls=[
                                ft.Row(vertical_alignment=ft.CrossAxisAlignment.BASELINE, spacing=6, controls=[
                                    ft.Text(t_part, size=38, weight=ft.FontWeight.W_400, color="white"),
                                    ft.Text(ap_part, size=16, weight=ft.FontWeight.W_600, color=BLUE),
                                ]),
                                ft.Text(f"{al['label'] or 'Alarm'}  •  {format_when(al)}", size=13, color=PURPLE),
                            ]),
                            ft.Row(spacing=0, controls=[
                                ft.Switch(value=al["enabled"], active_color=PURPLE, on_change=lambda e, x=al: x.update({"enabled": e.control.value})),
                                ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Edit", icon_color="#A1A1AA", on_click=lambda e, x=al: open_dialog(x)),
                                ft.IconButton(ft.Icons.DELETE_OUTLINE_ROUNDED, tooltip="Remove", icon_color="#F87171", on_click=lambda e, x=al: (normal_alarms.remove(x), refresh(), page.update())),
                            ]),
                        ],
                    ),
                )
            )

    def save_alarm(e):
        try:
            _, _, formatted = parse_12h(t_in.value, ap_in.value)
            if when_mode.value == "Date":
                datetime.strptime(date_in.value.strip(), "%Y-%m-%d")
                data = {"time": formatted, "label": lbl_in.value.strip(), "mode": "Date", "date": date_in.value.strip(), "yearly": yearly_chk.value, "enabled": True}
            else:
                ordered = [d for d in DAYS if d in selected_days]
                data = {"time": formatted, "label": lbl_in.value.strip(), "mode": "Days", "days": ordered, "enabled": True}

            if edit_state["target"] is not None:
                edit_state["target"].update(data)
            else:
                normal_alarms.append(data)

            dlg.open = False
            refresh()
            page.update()
        except Exception:
            pass

    dlg = ft.AlertDialog(
        bgcolor=CARD_BG,
        title=dlg_title,
        content=ft.Column(tight=True, spacing=10, controls=[ft.Row([t_in, ap_in]), when_mode, days_row, date_col, lbl_in]),
        actions=[
            ft.TextButton("Cancel", on_click=lambda e: (setattr(dlg, "open", False), page.update())),
            ft.Button("Save", bgcolor=PURPLE, color="white", on_click=save_alarm),
        ],
    )
    page.overlay.append(dlg)
    refresh()

    return ft.Column(expand=True, spacing=12, controls=[
        normal_list,
        ft.Container(alignment=ft.Alignment.CENTER, padding=4, content=ft.FloatingActionButton(icon=ft.Icons.ADD_ROUNDED, bgcolor=PURPLE, foreground_color="white", on_click=lambda e: open_dialog(None))),
    ])
