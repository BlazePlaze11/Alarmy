from datetime import datetime
import flet as ft
from logic import generate_interval_schedule
from alarms_tab import DAYS, format_when

PURPLE = "#8B5CF6"
BLUE = "#3B82F6"
CARD_BG = "#1E1E22"

def build_interval_tab(page, interval_alarms):
    interval_list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
    edit_state = {"target": None}

    empty_msg = ft.Container(
        expand=True, alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8,
            controls=[
                ft.Icon(ft.Icons.REPEAT_ROUNDED, size=48, color="#4A4A52"),
                ft.Text("No interval alarms set", size=18, weight=ft.FontWeight.W_600, color="#9E9EA9"),
                ft.Text("Tap + to repeat every X minutes, hours, days, months, or years", size=13, color="#6E6E7A"),
            ],
        ),
    )

    i_every = ft.TextField(label="Every", value="2", width=80, border_radius=12, keyboard_type=ft.KeyboardType.NUMBER)
    i_unit = ft.Dropdown(
        label="Unit", value="Hours", width=135, border_radius=12,
        options=[ft.dropdown.Option(u) for u in ("Minutes", "Hours", "Days", "Months", "Years")],
    )
    i_win = ft.Switch(label="Within time period", value=True, active_color=PURPLE)
    i_start = ft.TextField(label="Start Time", value="08:00", width=105, border_radius=12)
    i_start_ap = ft.Dropdown(value="AM", width=85, border_radius=12, options=[ft.dropdown.Option("AM"), ft.dropdown.Option("PM")])
    i_end = ft.TextField(label="End Time", value="08:00", width=105, border_radius=12)
    i_end_ap = ft.Dropdown(value="PM", width=85, border_radius=12, options=[ft.dropdown.Option("AM"), ft.dropdown.Option("PM")])

    when_mode = ft.Dropdown(label="When", value="Days", width=140, border_radius=12, options=[ft.dropdown.Option("Days"), ft.dropdown.Option("Date")])
    i_date = ft.TextField(label="Date (YYYY-MM-DD)", value=datetime.now().strftime("%Y-%m-%d"), width=175, border_radius=12)
    i_yearly = ft.Checkbox(label="Repeat every year", value=False, active_color=PURPLE)

    i_label = ft.TextField(label="Label (optional)", hint_text="e.g. Drink water", border_radius=12)
    i_preview = ft.Text("", size=12, color=BLUE)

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

    end_row = ft.Row([i_end, i_end_ap])
    days_row = ft.Row(spacing=6, controls=list(day_btns.values()))
    date_col = ft.Column(visible=False, spacing=4, controls=[i_date, i_yearly])

    def update_ui(e=None):
        is_subday = i_unit.value in ("Minutes", "Hours")
        is_date = when_mode.value == "Date"

        i_win.visible = is_subday
        end_row.visible = is_subday and i_win.value
        when_mode.visible = is_subday
        days_row.visible = is_subday and not is_date
        date_col.visible = (not is_subday) or is_date
        i_yearly.visible = is_subday and is_date
        i_date.label = "Date (YYYY-MM-DD)" if is_subday else "Start Date (YYYY-MM-DD)"

        try:
            _, prev = generate_interval_schedule(int(i_every.value or 0), i_unit.value, i_win.value, i_start.value, i_start_ap.value, i_end.value, i_end_ap.value, i_date.value)
            i_preview.value = f"Rings: {prev}" if prev else "Enter valid interval & time"
        except Exception:
            i_preview.value = "Check HH:MM or YYYY-MM-DD format"
        page.update()

    for c in (i_every, i_win, i_start, i_end, i_date):
        c.on_change = update_ui
    for dd in (i_unit, i_start_ap, i_end_ap, when_mode):
        dd.on_select = update_ui

    dlg_title = ft.Text("New Interval Alarm", weight=ft.FontWeight.BOLD)

    def open_dialog(item=None):
        edit_state["target"] = item
        if item is None:
            dlg_title.value = "New Interval Alarm"
            i_every.value, i_unit.value, i_win.value = "2", "Hours", True
            i_start.value, i_start_ap.value = "08:00", "AM"
            i_end.value, i_end_ap.value = "08:00", "PM"
            when_mode.value = "Days"
            selected_days.clear()
            selected_days.update(DAYS)
            i_date.value = datetime.now().strftime("%Y-%m-%d")
            i_yearly.value = False
            i_label.value = ""
        else:
            dlg_title.value = "Edit Interval Alarm"
            i_every.value = str(item["every"])
            i_unit.value = item["unit"]
            i_win.value = item["use_window"]
            i_start.value, i_start_ap.value = item["start"], item["start_ampm"]
            i_end.value, i_end_ap.value = item["end"], item["end_ampm"]
            when_mode.value = item.get("mode", "Days")
            selected_days.clear()
            selected_days.update(item.get("days", DAYS))
            i_date.value = item.get("date", datetime.now().strftime("%Y-%m-%d"))
            i_yearly.value = item.get("yearly", False)
            i_label.value = item.get("label", "")
        sync_day_colors()
        update_ui()
        dlg.open = True
        page.update()

    def refresh():
        interval_list.controls.clear()
        if not interval_alarms:
            interval_list.controls.append(empty_msg)
            return
        for item in interval_alarms:
            if item["unit"] in ("Minutes", "Hours"):
                desc = f"{item['start']} {item['start_ampm']} – {item['end']} {item['end_ampm']}" if item["use_window"] else "All day"
                sub = f"{item['label'] or 'Interval'}  •  {format_when(item)}"
            else:
                desc = f"Starts {item['start_date']} at {item['start']} {item['start_ampm']}"
                sub = item["label"] or "Calendar Interval"

            interval_list.controls.append(
                ft.Container(
                    bgcolor=CARD_BG, border_radius=22, padding=ft.Padding.symmetric(horizontal=18, vertical=14),
                    border=ft.Border.all(1, "#2C2C32"),
                    on_click=lambda e, al=item: open_dialog(al),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(spacing=4, expand=True, controls=[
                                ft.Text(f"Every {item['every']} {item['unit']}", size=20, weight=ft.FontWeight.BOLD, color="white"),
                                ft.Text(desc, size=13, color=BLUE),
                                ft.Text(sub, size=12, color=PURPLE),
                            ]),
                            ft.Row(spacing=0, controls=[
                                ft.Switch(value=item["enabled"], active_color=PURPLE, on_change=lambda e, al=item: al.update({"enabled": e.control.value})),
                                ft.IconButton(ft.Icons.EDIT_OUTLINED, tooltip="Edit", icon_color="#A1A1AA", on_click=lambda e, al=item: open_dialog(al)),
                                ft.IconButton(ft.Icons.DELETE_OUTLINE_ROUNDED, tooltip="Remove", icon_color="#F87171", on_click=lambda e, al=item: (interval_alarms.remove(al), refresh(), page.update())),
                            ]),
                        ],
                    ),
                )
            )

    def save_interval(e):
        try:
            val = int(i_every.value)
            sched, _ = generate_interval_schedule(val, i_unit.value, i_win.value, i_start.value, i_start_ap.value, i_end.value, i_end_ap.value, i_date.value)
            if sched:
                if i_unit.value in ("Minutes", "Hours") and when_mode.value == "Date":
                    datetime.strptime(i_date.value.strip(), "%Y-%m-%d")
                ordered = [d for d in DAYS if d in selected_days]
                data = {
                    "every": val, "unit": i_unit.value, "use_window": i_win.value,
                    "start": i_start.value.strip(), "start_ampm": i_start_ap.value,
                    "end": i_end.value.strip(), "end_ampm": i_end_ap.value,
                    "mode": when_mode.value, "date": i_date.value.strip(), "start_date": i_date.value.strip(),
                    "yearly": i_yearly.value, "label": i_label.value.strip(),
                    "days": ordered, "schedule": sched, "enabled": True,
                }
                if edit_state["target"] is not None:
                    edit_state["target"].update(data)
                else:
                    interval_alarms.append(data)

                dlg.open = False
                refresh()
                page.update()
        except Exception:
            pass

    update_ui()
    dlg = ft.AlertDialog(
        bgcolor=CARD_BG,
        title=dlg_title,
        content=ft.Column(tight=True, spacing=8, controls=[
            ft.Row([i_every, i_unit]), i_win,
            ft.Row([i_start, i_start_ap]), end_row,
            when_mode, days_row, date_col, i_label, i_preview,
        ]),
        actions=[
            ft.TextButton("Cancel", on_click=lambda e: (setattr(dlg, "open", False), page.update())),
            ft.Button("Save", bgcolor=PURPLE, color="white", on_click=save_interval),
        ],
    )
    page.overlay.append(dlg)
    refresh()

    return ft.Column(expand=True, spacing=12, controls=[
        interval_list,
        ft.Container(alignment=ft.Alignment.CENTER, padding=4, content=ft.FloatingActionButton(icon=ft.Icons.ADD_ROUNDED, bgcolor=PURPLE, foreground_color="white", on_click=lambda e: open_dialog(None))),
    ])
