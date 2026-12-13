import asyncio
import os
import sys
from datetime import datetime
import flet as ft
from alarms_tab import build_alarms_tab
from interval_tab import build_interval_tab
from timer_tab import build_timer_tab

PURPLE = "#8B5CF6"
BLUE = "#3B82F6"
DARK_BG = "#121214"
CARD_BG = "#1E1E22"

def play_loop_sound(stop_flag):
    """Plays assets/alarm.wav in a loop on Windows while ringing."""
    if sys.platform == "win32":
        import winsound
        wav_path = os.path.join(os.path.abspath("."), "assets", "alarm.wav")
        if hasattr(sys, "_MEIPASS"):
            wav_path = os.path.join(sys._MEIPASS, "assets", "alarm.wav")
        if os.path.exists(wav_path):
            winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)

def stop_loop_sound():
    if sys.platform == "win32":
        import winsound
        winsound.PlaySound(None, 0)

async def main(page: ft.Page):
    page.title = "Alarmy"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = DARK_BG
    page.window.width = 400
    page.window.height = 780
    page.padding = 0

    normal_alarms, interval_alarms, triggered = [], [], set()
    t_state = {"sec": 300, "default": 300, "run": False}
    t_disp = ft.Text("00:05:00", size=50, weight=ft.FontWeight.W_400, color="white")
    start_btn = ft.Button("Start", bgcolor=PURPLE, color="white", width=120, height=48)
    ringing_state = {"active": False}

    # Flet Audio player (works on Android / Web / Desktop)
    audio_player = None
    try:
        audio_player = ft.Audio(src="alarm.wav", autoplay=False, release_mode=ft.ReleaseMode.LOOP)
        page.overlay.append(audio_player)
    except Exception:
        audio_player = None

    # --- FULL-SCREEN RINGING TAKEOVER (Like Phone Clock App) ---
    ring_title = ft.Text("Alarm", size=34, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER)
    ring_time = ft.Text("07:30 AM", size=22, weight=ft.FontWeight.W_600, color=BLUE)

    def dismiss_ring(e=None):
        ringing_state["active"] = False
        fullscreen_ring.visible = False
        stop_loop_sound()
        if audio_player:
            try:
                audio_player.pause()
            except Exception:
                pass
        page.update()

    fullscreen_ring = ft.Container(
        visible=False,
        expand=True,
        bgcolor="#101014",
        padding=24,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        ft.Container(
                            width=120, height=120, border_radius=60,
                            bgcolor="#1E1E26", border=ft.Border.all(4, PURPLE),
                            alignment=ft.Alignment.CENTER,
                            content=ft.Image(src="icon.png", width=72, height=72, border_radius=8),
                        ),
                        ring_title,
                        ring_time,
                    ],
                ),
                ft.Button(
                    "Stop",
                    icon=ft.Icons.ALARM_OFF_ROUNDED,
                    bgcolor=PURPLE,
                    color="white",
                    width=220,
                    height=64,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=32), text_style=ft.TextStyle(size=22, weight=ft.FontWeight.BOLD)),
                    on_click=dismiss_ring,
                ),
            ],
        ),
    )

    def trigger_ring(label_msg, time_msg):
        ringing_state["active"] = True
        ring_title.value = label_msg
        ring_time.value = time_msg
        fullscreen_ring.visible = True
        play_loop_sound(ringing_state)
        if audio_player:
            try:
                audio_player.play()
            except Exception:
                pass
        page.update()

    # --- MAIN APP UI ---
    header = ft.Container(
        padding=ft.Padding.only(bottom=8),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(spacing=10, controls=[
                    ft.Image(src="icon.png", width=36, height=36, border_radius=3),
                    ft.Text("Alarmy", size=24, weight=ft.FontWeight.BOLD, color="white"),
                ]),
                ft.Text("Alarms", size=14, weight=ft.FontWeight.W_600, color=BLUE),
            ],
        ),
    )
    tab_badge = header.content.controls[1]

    alarms_tab = build_alarms_tab(page, normal_alarms)
    interval_tab = build_interval_tab(page, interval_alarms)
    timer_tab = build_timer_tab(page, t_state, t_disp, start_btn)

    body = ft.Container(content=alarms_tab, expand=True)

    def switch_tab(e):
        idx = e.control.selected_index
        body.content = [alarms_tab, interval_tab, timer_tab][idx]
        tab_badge.value = ["Alarms", "Interval", "Timer"][idx]
        page.update()

    nav_bar = ft.NavigationBar(
        selected_index=0, bgcolor=CARD_BG, indicator_color=PURPLE,
        on_change=switch_tab,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.ALARM_OUTLINED, selected_icon=ft.Icons.ALARM, label="Alarms"),
            ft.NavigationBarDestination(icon=ft.Icons.REPEAT_ROUNDED, label="Interval"),
            ft.NavigationBarDestination(icon=ft.Icons.TIMER_OUTLINED, selected_icon=ft.Icons.TIMER, label="Timer"),
        ],
    )

    main_screen = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=16, right=16, top=16),
        content=ft.Column(expand=True, controls=[header, body, nav_bar]),
    )

    # Stack places the full-screen ringing screen directly over the entire app
    page.add(ft.Stack(expand=True, controls=[main_screen, fullscreen_ring]))

    async def clock_loop():
        while True:
            now = datetime.now()
            hhmm_ap = now.strftime("%I:%M %p")
            today_ymd = now.strftime("%Y-%m-%d")
            today_md = now.strftime("%m-%d")
            today_name = now.strftime("%a")
            mkey = f"{today_ymd} {hhmm_ap}"

            for i, al in enumerate(normal_alarms):
                if not al["enabled"] or al["time"] != hhmm_ap or f"n{i}_{mkey}" in triggered:
                    continue
                if al.get("mode") == "Date":
                    match = (al["date"][5:] == today_md) if al.get("yearly") else (al["date"] == today_ymd)
                    if match:
                        triggered.add(f"n{i}_{mkey}")
                        if not al.get("yearly"):
                            al["enabled"] = False
                        trigger_ring(al["label"] or "Alarm", hhmm_ap)
                elif today_name in al.get("days", []):
                    triggered.add(f"n{i}_{mkey}")
                    trigger_ring(al["label"] or "Alarm", hhmm_ap)

            for i, it in enumerate(interval_alarms):
                if not it["enabled"] or f"i{i}_{mkey}" in triggered:
                    continue
                if it["unit"] in ("Minutes", "Hours"):
                    if hhmm_ap not in it["schedule"]:
                        continue
                    if it.get("mode") == "Date":
                        match = (it["date"][5:] == today_md) if it.get("yearly") else (it["date"] == today_ymd)
                        if match:
                            triggered.add(f"i{i}_{mkey}")
                            trigger_ring(it["label"] or "Interval Alarm", hhmm_ap)
                    elif today_name in it.get("days", []):
                        triggered.add(f"i{i}_{mkey}")
                        trigger_ring(it["label"] or "Interval Alarm", hhmm_ap)
                elif mkey in it["schedule"]:
                    triggered.add(f"i{i}_{mkey}")
                    trigger_ring(it["label"] or "Interval Alarm", mkey)

            if t_state["run"] and t_state["sec"] > 0:
                t_state["sec"] -= 1
                s = t_state["sec"]
                t_disp.value = f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"
                if s == 0:
                    t_state["run"] = False
                    start_btn.content, start_btn.bgcolor = "Start", PURPLE
                    trigger_ring("Timer Finished", "00:00:00")
                page.update()
            await asyncio.sleep(1)

    page.run_task(clock_loop)

ft.run(main, assets_dir="assets")
