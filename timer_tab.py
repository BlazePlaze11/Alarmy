import flet as ft

def build_timer_tab(page, t_state, t_disp, start_btn):
    fmt = lambda s: f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"

    th_in = ft.TextField(label="Hrs", value="0", width=70, keyboard_type=ft.KeyboardType.NUMBER)
    tm_in = ft.TextField(label="Min", value="5", width=70, keyboard_type=ft.KeyboardType.NUMBER)
    ts_in = ft.TextField(label="Sec", value="0", width=70, keyboard_type=ft.KeyboardType.NUMBER)

    def apply_custom(e):
        try:
            total = max(1, int(th_in.value or 0) * 3600 + int(tm_in.value or 0) * 60 + int(ts_in.value or 0))
            t_state.update({"sec": total, "default": total, "run": False})
            t_disp.value = fmt(total)
            start_btn.content, start_btn.bgcolor = "Start", "#8AB4F8"
            dlg.open = False
            page.update()
        except Exception:
            pass

    dlg = ft.AlertDialog(
        title=ft.Text("Set Timer"),
        content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[th_in, tm_in, ts_in]),
        actions=[
            ft.TextButton("Cancel", on_click=lambda e: (setattr(dlg, "open", False), page.update())),
            ft.Button("Set", bgcolor="#8AB4F8", color="#0E0E10", on_click=apply_custom),
        ],
    )
    page.overlay.append(dlg)

    def open_picker(e):
        if not t_state["run"]:
            th_in.value = str(t_state["sec"] // 3600)
            tm_in.value = str((t_state["sec"] % 3600) // 60)
            ts_in.value = str(t_state["sec"] % 60)
            dlg.open = True
            page.update()

    def add_sec(s):
        t_state["sec"] = max(0, t_state["sec"] + s)
        t_disp.value = fmt(t_state["sec"])
        page.update()

    def toggle_timer(e):
        if t_state["sec"] > 0:
            t_state["run"] = not t_state["run"]
            start_btn.content = "Pause" if t_state["run"] else "Start"
            start_btn.bgcolor = "#F28B82" if t_state["run"] else "#8AB4F8"
            page.update()

    def reset_timer(e):
        t_state.update({"run": False, "sec": t_state["default"]})
        start_btn.content, start_btn.bgcolor = "Start", "#8AB4F8"
        t_disp.value = fmt(t_state["default"])
        page.update()

    start_btn.on_click = toggle_timer
    timer_circle = ft.Container(
        width=270, height=270, border_radius=135, border=ft.Border.all(4, "#8AB4F8"),
        alignment=ft.Alignment.CENTER, on_click=open_picker, tooltip="Tap to set custom time",
        content=ft.Column(alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[
            t_disp,
            ft.Text("Tap time to edit", size=12, color="#888888"),
        ]),
    )

    return ft.Column(expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[
        ft.Row([ft.Text("Timer", size=28, weight=ft.FontWeight.BOLD)]),
        ft.Container(height=20), timer_circle, ft.Container(height=24),
        ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
            ft.Button("+1:00", bgcolor="#1C1C1E", color="white", on_click=lambda e: add_sec(60)),
            ft.Button("+5:00", bgcolor="#1C1C1E", color="white", on_click=lambda e: add_sec(300)),
            ft.Button("+10:00", bgcolor="#1C1C1E", color="white", on_click=lambda e: add_sec(600)),
        ]),
        ft.Container(height=20),
        ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
            start_btn,
            ft.Button("Reset", bgcolor="#1C1C1E", color="white", width=120, height=48, on_click=reset_timer),
        ]),
    ])
