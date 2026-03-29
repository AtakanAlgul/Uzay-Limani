import math
import os
import csv
import datetime
from physics import PhysicsEngine

class Rocket:
    def __init__(self, name, mass_dry, mass_fuel, thrust_max, isp):
        self.name = name
        self.base_mass_dry = mass_dry
        self.base_mass_fuel = mass_fuel
        self.thrust_max = thrust_max
        self.isp = isp
        
        self.mass_dry = mass_dry
        self.mass_fuel = mass_fuel
        self.mass_payload = 0.0
        
        self.pos_x = 0.0
        self.pos_y = 0.0
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.pitch_deg = 90.0
        
        self.throttle_pct = 0.0
        
        self.eco_carbon_kg = 0.0
        self.eco_noise_db = 45.0
        
        self.is_landed = True
        self.is_landed_moon = False
        self.crash = False
        self.is_destroyed = False
        
        # FMEA ve Profesyonel Dinamikler
        self.engine_failure = False
        self.sensor_failure = False
        self.q = 0.0
        self.orbit_achieved = False
        
        self.rotation_angle = 0.0 
        self.angular_velocity = 0.0
        
        self.physics = PhysicsEngine()
        
        self.log_file = None
        self.log_writer = None
        self.sim_time = 0.0
        self.log_timer = 0.0
        self._init_logger()

    def _init_logger(self):
        if not os.path.exists("logs"):
            os.makedirs("logs")
        filename = f"logs/flight_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        try:
            self.log_file = open(filename, 'w', newline='')
            self.log_writer = csv.writer(self.log_file)
            self.log_writer.writerow(["Time_s", "Altitude_m", "VelocityX_ms", "VelocityY_ms", "Mass_kg", "Thrust_N", "DynamicPressure_Pa", "Pitch_deg"])
        except Exception:
            self.log_file = None
            self.log_writer = None

    def log_telemetry(self):
        if self.log_writer:
            self.log_writer.writerow([
                f"{self.sim_time:.2f}",
                f"{self.pos_y:.2f}",
                f"{self.vel_x:.2f}",
                f"{self.vel_y:.2f}",
                f"{self.total_mass():.2f}",
                f"{self.thrust_n():.2f}",
                f"{self.q:.2f}",
                f"{self.pitch_deg:.2f}"
            ])
            self.log_file.flush()

    @property
    def altitude(self):
        return self.pos_y

    @property
    def velocity(self):
        return math.sqrt(self.vel_x**2 + self.vel_y**2)

    def reset(self, mass_payload=0.0):
        self.pos_x = 0.0
        self.pos_y = 0.0
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.pitch_deg = 90.0
        self.throttle_pct = 0.0
        self.mass_dry = self.base_mass_dry
        self.mass_fuel = self.base_mass_fuel
        self.mass_payload = mass_payload
        self.eco_carbon_kg = 0.0
        self.eco_noise_db = 45.0
        self.is_landed = True
        self.is_landed_moon = False
        self.crash = False
        self.is_destroyed = False
        self.engine_failure = False
        self.sensor_failure = False
        self.q = 0.0
        self.orbit_achieved = False
        self.rotation_angle = 0.0
        self.angular_velocity = 0.0
        self.sim_time = 0.0
        self.log_timer = 0.0

    def set_throttle(self, pct):
        if self.is_destroyed or self.engine_failure:
            self.throttle_pct = 0.0
            return
        self.throttle_pct = max(0.0, min(1.0, pct))
        
    def adjust_pitch(self, dpitch):
        if self.is_destroyed: return
        self.pitch_deg += dpitch
        if self.pitch_deg > 360: self.pitch_deg -= 360
        if self.pitch_deg < 0: self.pitch_deg += 360
        
    def total_mass(self):
        return self.mass_dry + self.mass_fuel + self.mass_payload
        
    def thrust_n(self):
        if self.mass_fuel <= 0 or self.is_destroyed or self.engine_failure:
            return 0.0
        return self.thrust_max * self.throttle_pct

    def _get_acceleration(self, y, vx, vy, mass, thrust):
        y = max(0.0, y) # Zemin altina sarkmayi engelle
        rho = self.physics.calculate_atmospheric_density(y)
        ax, ay, q = self.physics.calculate_acceleration_2d(
            thrust, mass, self.pitch_deg, vx, vy, rho, y
        )
        return ax, ay, q

    def break_apart(self):
        if not self.is_destroyed:
            self.is_destroyed = True
            self.mass_fuel = 0.0
            self.throttle_pct = 0.0
            self.angular_velocity = 750.0  # tumbling

    def update(self, dt, environment):
        if self.crash:
            self.throttle_pct = 0.0
            return
            
        self.sim_time += dt
        thrust = self.thrust_n()
        
        if thrust > 0:
            fuel_burned = self.physics.calculate_fuel_consumption(thrust, self.isp) * dt
            if self.mass_fuel > fuel_burned:
                self.mass_fuel -= fuel_burned
            else:
                self.mass_fuel = 0.0
                thrust = 0.0
                self.throttle_pct = 0.0

        if not self.is_destroyed:
            status = "STABLE"
            # Dünya Otopilotu (Dünya'ya düşerken hız negatiftir)
            if self.vel_y < -2.0 and 80 <= self.pitch_deg <= 100:
                status = self.physics.check_landing_safety(self.pos_y, self.vel_y, self.thrust_max, self.total_mass())
                    
            if status == "ACTIVATE_RETRO_ROCKETS":
                self.set_throttle(1.0)
                thrust = self.thrust_n()

        t_mass = self.total_mass()
        
        # Hover Cinematic Landing Logic
        if not hasattr(self, "moon_landing_sequence"):
            self.moon_landing_sequence = False
            
        if not self.crash and not self.is_destroyed and not self.is_landed_moon:
            # Aya tam hizasina geldiginde tetikle:
            if self.pos_y >= self.physics.D_moon and self.vel_y > 0 and not self.moon_landing_sequence:
                self.moon_landing_sequence = True

        if getattr(self, "moon_landing_sequence", False):
            pdiff = (90.0 - self.pitch_deg) % 360
            if pdiff > 180: pdiff -= 360
            self.pitch_deg += pdiff * dt * 2.5
            
            self.vel_x *= max(0.0, 1.0 - dt * 2.0)
            
            if not hasattr(self, "moon_land_timer"):
                self.moon_land_timer = 0.0
            self.moon_land_timer += dt
            
            target_alt = self.physics.D_moon + 100.0  # 5100m
            
            if self.pos_y < target_alt - 5.0 and self.moon_land_timer < 4.0:
                # 5100'e cik, 100m "aydan sonra"
                target_vy = 20.0 
                self.throttle_pct = 0.5
            else:
                if not hasattr(self, "moon_descend_timer"):
                    self.moon_descend_timer = 0.0
                self.moon_descend_timer += dt
                
                if self.moon_descend_timer < 2.0:
                    # 5100'de hover yap
                    target_vy = 0.0 
                    self.throttle_pct = 0.2
                elif self.pos_y > self.physics.D_moon + 15:
                    # 5000'e dogru in (asagi inmek hiz negatif demek)
                    target_vy = -8.0 
                    self.throttle_pct = 0.1
                else:
                    # Yumusak dokunus
                    target_vy = -2.0
                    self.throttle_pct = 0.15
                
            self.vel_y += (target_vy - self.vel_y) * dt * 4.0
            self.pos_x += self.vel_x * dt
            self.pos_y += self.vel_y * dt
            self.sim_time += dt
            self.q = 0.0
            
            # Descend asamasinda yeniden 5000 (D_moon)'a varinca gercek inis tamamlanir
            if getattr(self, "moon_descend_timer", 0.0) > 2.0 and self.pos_y <= self.physics.D_moon:
                self.pos_y = self.physics.D_moon
                self.vel_x = 0.0
                self.vel_y = 0.0
                self.is_landed_moon = True
                self.moon_landing_sequence = False
                self.throttle_pct = 0.0
                self.rotation_angle = 0.0
                self.pitch_deg = 90.0

        else:
            # --- Runge-Kutta 4 (RK4) Nümerik Entegrasyonu ---
            # k1
            ax1, ay1, q1 = self._get_acceleration(self.pos_y, self.vel_x, self.vel_y, t_mass, thrust)
            vx1 = self.vel_x
            vy1 = self.vel_y
            
            # k2
            ax2, ay2, _ = self._get_acceleration(self.pos_y + 0.5*dt*vy1, self.vel_x + 0.5*dt*ax1, self.vel_y + 0.5*dt*ay1, t_mass, thrust)
            vx2 = self.vel_x + 0.5*dt*ax1
            vy2 = self.vel_y + 0.5*dt*ay1
            
            # k3
            ax3, ay3, _ = self._get_acceleration(self.pos_y + 0.5*dt*vy2, self.vel_x + 0.5*dt*ax2, self.vel_y + 0.5*dt*ay2, t_mass, thrust)
            vx3 = self.vel_x + 0.5*dt*ax2
            vy3 = self.vel_y + 0.5*dt*ay2
            
            # k4
            ax4, ay4, _ = self._get_acceleration(self.pos_y + dt*vy3, self.vel_x + dt*ax3, self.vel_y + dt*ay3, t_mass, thrust)
            vx4 = self.vel_x + dt*ax3
            vy4 = self.vel_y + dt*ay3
            
            self.vel_x += (dt / 6.0) * (ax1 + 2*ax2 + 2*ax3 + ax4)
            self.vel_y += (dt / 6.0) * (ay1 + 2*ay2 + 2*ay3 + ay4)
            self.pos_x += (dt / 6.0) * (vx1 + 2*vx2 + 2*vx3 + vx4)
            self.pos_y += (dt / 6.0) * (vy1 + 2*vy2 + 2*vy3 + vy4)
            self.q = q1 
        # ------------------------------------------------
        
        # Yörünge Hedefi
        if self.vel_x > 7500.0 and self.pos_y > 100000.0 and not self.is_destroyed:
            self.orbit_achieved = True

        # Zemin Çarpışması
        if self.pos_y <= 0.0:
            self.pos_y = 0.0
            if self.vel_y < 0.0 or abs(self.vel_x) > 0.1:
                if self.vel_y < -2.5 or abs(self.vel_x) > 2.5 or self.is_destroyed:
                    self.crash = True
                
                if not self.crash and not self.is_destroyed:
                    self.vel_x = 0.0
                    self.vel_y = 0.0
                    self.is_landed = True
                    self.throttle_pct = 0.0
                    self.rotation_angle = 0.0
                    self.angular_velocity = 0.0
                    self.pitch_deg = 90.0
                    
        elif self.pos_y >= self.physics.D_moon and not getattr(self, "moon_landing_sequence", False): # Ay Zemini
            self.pos_y = self.physics.D_moon
            if self.vel_y > 0.0 or abs(self.vel_x) > 0.1:
                # Ay'a sert vurma kontrolü (Mini-Moon otopilotu için 20m/s tolerans)
                if self.vel_y > 20.0 or abs(self.vel_x) > 10.0 or self.is_destroyed:
                    self.crash = True
                    
                if not self.crash and not self.is_destroyed:
                    self.vel_x = 0.0
                    self.vel_y = 0.0
                    self.is_landed_moon = True
                    self.throttle_pct = 0.0
                    self.rotation_angle = 0.0
                    self.angular_velocity = 0.0
                    self.pitch_deg = 90.0
        else:
            if not getattr(self, "moon_landing_sequence", False):
                self.is_landed = False
                self.is_landed_moon = False

        if self.is_destroyed:
            self.rotation_angle += self.angular_velocity * dt
            
        eco = self.physics.calculate_eco_impact(thrust, dt)
        self.eco_noise_db = eco["noise_db"]
        if not self.is_destroyed:
            self.eco_carbon_kg += eco["carbon_kg"]
            
        # Telemetry Logging
        self.log_timer += dt
        if self.log_timer >= 1.0:
            self.log_telemetry()
            self.log_timer = 0.0
