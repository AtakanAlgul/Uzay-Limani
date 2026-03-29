import sys
import pygame
import random
import requests
import threading
import time

from physics import PhysicsEngine
from rocket import Rocket
from ui import SimulatorUI, MenuUI, StartMenuUI
import report_generator

def fetch_weather(lat, lon, offset_hours, callback):
    # Open-meteo hourly forecast API
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&hourly=temperature_2m,windspeed_10m,weathercode&timezone=auto"
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            weather_code = 0
            temp = 20.0
            wind = 10.0
            
            if offset_hours == 0 and "current_weather" in data:
                cw = data["current_weather"]
                weather_code = cw.get("weathercode", 0)
                temp = cw.get("temperature", 20.0)
                wind = cw.get("windspeed", 10.0)
            elif "hourly" in data:
                hourly = data["hourly"]
                if offset_hours < len(hourly.get("time", [])):
                    weather_code = hourly["weathercode"][offset_hours]
                    temp = hourly["temperature_2m"][offset_hours]
                    wind = hourly["windspeed_10m"][offset_hours]
                    
            # Interpret weathercode according to WMO
            if weather_code in [95, 96, 99]: w_str = "THUNDERSTORM"
            elif weather_code >= 51 and weather_code <= 67: w_str = "RAIN"
            elif weather_code in [1, 2, 3]: w_str = "CLOUDY"
            else: w_str = "CLEAR"
            
            env = {
                "wind_speed": wind,
                "weather": w_str,
                "temperature": temp,
                "payload_mass": 0.0
            }
            callback(env, data, None)
            return
    except Exception as e:
        pass
    
    # Fallback/Offline situation
    env = {
        "wind_speed": round(random.uniform(0.0, 95.0), 1),
        "weather": random.choice(["CLEAR", "CLEAR", "CLOUDY", "RAIN", "THUNDERSTORM"]),
        "temperature": round(random.uniform(-10.0, 45.0), 1),
        "payload_mass": 0.0
    }
    callback(env, None, "Bağlantı Hatası")

def main():
    pygame.init()
    
    state = "START_MENU"
    start_ui = StartMenuUI(screen_width=1400, screen_height=900)
    menu_ui = MenuUI(screen_width=1400, screen_height=900)
    sim_ui = None
    physics = None
    rocket = None
    environment = None

    clock = pygame.time.Clock()
    running = True

    auto_launch = False
    warp_speeds = [1, 5, 10, 50, 100, 1000, 10000, 100000]
    warp_index = 0
    bg_fetch_timer = 0.0
    last_nav = (-1, -1)
    
    # Kapsam (Scope) sabitlemeleri
    sim_risk_pct = 5
    sim_flight_time = 0.0
    abort_triggered = False

    def bg_weather_callback(env_data, raw_data, error_msg):
        menu_ui.current_weather = env_data
        menu_ui.full_weather_data = raw_data

    accumulator = 0.0
    while running:
        raw_dt = clock.tick(60) / 1000.0
        raw_dt = min(raw_dt, 0.05)
        
        if state == "START_MENU":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                res = start_ui.handle_event(event)
                if res == "START":
                    state = "MENU"
                elif res == "EXIT":
                    running = False
            start_ui.render(raw_dt)
            
        elif state == "MENU":
            sel_loc = menu_ui.sel_loc
            sel_date = menu_ui.sel_date
            
            if (sel_loc, sel_date) != last_nav:
                last_nav = (sel_loc, sel_date)
                menu_ui.current_weather = None
                bg_fetch_timer = time.time() + 0.8
            
            if bg_fetch_timer > 0 and time.time() >= bg_fetch_timer:
                bg_fetch_timer = 0
                sel = menu_ui.get_selections()
                threading.Thread(target=fetch_weather, args=(sel["location"]["lat"], sel["location"]["lon"], sel["date_offset_hours"], bg_weather_callback), daemon=True).start()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                res = menu_ui.handle_event(event)
                if res == "LAUNCH":
                    if menu_ui.current_weather is not None:
                        environment = menu_ui.current_weather
                        sel = menu_ui.get_selections()
                        roc_data = sel["rocket"]
                        
                        physics = PhysicsEngine()
                        rocket = Rocket(
                            name=roc_data["name"],
                            mass_dry=roc_data["dry"],
                            mass_fuel=roc_data["fuel"],
                            thrust_max=roc_data["thrust"],
                            isp=roc_data["isp"]
                        )
                        sim_ui = SimulatorUI(screen_width=1400, screen_height=900)
                        sim_ui.loc_name = sel["location"]["name"]
                        sim_ui.rocket_name = roc_data["name"]
                        sim_ui.full_weather_data = sel.get("full_weather_data", None)
                        sim_ui.sel_date_hours = sel["date_offset_hours"]
                        sim_ui.risk_pct = sel.get("risk_pct", 5)
                        
                        state = "SIMULATION"
                        sim_risk_pct = sel.get("risk_pct", 5)
                        sim_flight_time = 0.0
                        abort_triggered = False
            
            menu_ui.render(raw_dt)
            
        elif state == "SIMULATION":
            time_warp = warp_speeds[warp_index]
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                sim_res = sim_ui.handle_event(event)
                if sim_res == "REPORT":
                    success = report_generator.generate_mission_report(
                        "Ucus_Raporu_ERROR404.pdf", 
                        sim_ui.rocket_name, 
                        sim_ui.loc_name, 
                        sim_ui.sel_date_hours, 
                        sim_ui.risk_pct, 
                        sim_ui.full_weather_data
                    )
                    if success:
                        sim_ui.report_generated = True
                        try:
                            import os, sys, subprocess
                            pdf_path = "Ucus_Raporu_ERROR404.pdf"
                            if sys.platform == "win32": os.startfile(pdf_path)
                            elif sys.platform == "darwin": subprocess.call(["open", pdf_path])
                            else: subprocess.call(["xdg-open", pdf_path])
                        except Exception as e:
                            pass

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        state = "MENU"
                        auto_launch = False
                        warp_index = 0
                        abort_triggered = False
                        # Return to Menu triggers a re-fetch since menu loop runs and handles states
                    elif event.key == pygame.K_w:
                        environment["wind_speed"] = round(random.uniform(0.0, 95.0), 1)
                    elif event.key == pygame.K_p:
                        if environment["payload_mass"] == 0: environment["payload_mass"] = 15000.0
                        else: environment["payload_mass"] = 0.0
                        rocket.reset(mass_payload=environment["payload_mass"])
                        sim_ui.alt_history.clear()
                        sim_ui.vel_history.clear()
                        sim_ui.explosion_triggered = False
                    elif event.key == pygame.K_t:
                        warp_index = (warp_index + 1) % len(warp_speeds)
                    elif event.key == pygame.K_l:
                        auto_launch = True
                        
            keys = pygame.key.get_pressed()
            
            FIXED_DT = 0.01
            accumulator += raw_dt * time_warp
            if accumulator > 0.5: 
                accumulator = 0.5 # spiral of death prevention
            
            # Input handling scaled purely by frames (for smooth feel regardless of physics rate)
            input_scale = raw_dt * 60.0
            if keys[pygame.K_SPACE]:
                rocket.set_throttle(rocket.throttle_pct + 0.04 * input_scale)
            else:
                if auto_launch: rocket.set_throttle(1.0)
                else: rocket.set_throttle(rocket.throttle_pct - 0.03 * input_scale)

            if keys[pygame.K_a]:
                rocket.adjust_pitch(15.0 * raw_dt * time_warp)
            if keys[pygame.K_d]:
                rocket.adjust_pitch(-15.0 * raw_dt * time_warp)
            if keys[pygame.K_x]:
                rocket.engine_failure = True
                rocket.set_throttle(0.0)
                auto_launch = False

            if auto_launch and rocket.altitude > 150000:
                auto_launch = False
                rocket.set_throttle(0.0)

            # --- Fixed Timestep Physics (Deterministik Döngü) ---
            while accumulator >= FIXED_DT:
                if not rocket.is_landed and not rocket.is_destroyed:
                    sim_flight_time += FIXED_DT
                    
                    if rocket.physics.check_structural_failure(environment, rocket.q, FIXED_DT):
                        rocket.break_apart()
                        
                    if sim_risk_pct > 50 and random.random() < 0.0001 * FIXED_DT * (sim_risk_pct / 100):
                        rocket.engine_failure = True
                        
                rocket.update(FIXED_DT, environment)
                accumulator -= FIXED_DT
                
            if rocket.engine_failure and rocket.vel_y < -40.0 and rocket.pos_y < 15000.0:
                abort_triggered = True
                rocket.vel_y *= 0.98

            sim_ui.render(rocket, environment, raw_dt, time_warp)

    pygame.quit()
    return

if __name__ == "__main__":
    main()
