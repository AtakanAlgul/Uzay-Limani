import math
import random

class PhysicsEngine:
    def __init__(self):
        # Precise Standard Gravity (for Isp)
        self.g0 = 9.80665
        # Newtonian Gravity Constants (Earth)
        self.G = 6.67430e-11
        self.M_earth = 5.972e24
        self.R_earth = 6371000.0
        
        # Lunar Gravity Constants
        self.M_moon = 7.342e22
        self.R_moon = 1737400.0
        self.D_moon = 5000.0 # Earth to Moon surface nominal distance
        
    def get_gravity(self, altitude):
        """ N-Body Gravity: Earth and Moon interaction (Scaled for Arcade Mini-Moon target) """
        if self.D_moon < 300_000_000:
            ratio = altitude / self.D_moon
            if ratio >= 0.5:
                # Ay çekim alanı (Yukarı doğru çeker, ivme negatiftir)
                scale = (ratio - 0.5) * 2.0
                return -1.62 * scale
            else:
                # Dünya çekim alanı
                r_earth = self.R_earth + max(0.0, altitude)
                g_earth = (self.G * self.M_earth) / (r_earth * r_earth)
                return g_earth * (1.0 - ratio * 2.0)
                
        # Gerçek boyut için normal N-Body:
        r_earth = self.R_earth + max(0.0, altitude)
        g_earth = (self.G * self.M_earth) / (r_earth * r_earth)
        dist_moon_surface = self.D_moon - altitude
        r_moon = self.R_moon + abs(dist_moon_surface)
        g_moon = (self.G * self.M_moon) / (r_moon * r_moon)
        
        if dist_moon_surface < 0:
            return g_earth + g_moon
            
        return g_earth - g_moon
    
    def calculate_fuel_consumption(self, thrust_n, isp):
        """
        Calculates fuel consumption in kg/s based on the Specific Impulse formula:
        dm/dt = F / (Isp * g)
        """
        if isp <= 0:
            return 0
        return thrust_n / (isp * self.g0)
        
    def check_landing_safety(self, altitude, vel_y, thrust_max, mass):
        """
        Suicide Burn Otopilotu (Dünya veya Ay'a göre hedefler)
        """
        if mass <= 0: return "STABLE"
        
        g_net = self.get_gravity(altitude)
        
        if g_net > 0: # Dünya Çekimi
            speed_downward = -vel_y
            if speed_downward < 1.0: return "STABLE"
            
            local_g = g_net
            max_accel = (thrust_max / mass) - local_g
            if max_accel <= 0: return "ACTIVATE_RETRO_ROCKETS"
            
            braking_dist = (speed_downward ** 2) / (2.0 * max_accel)
            safe_margin = braking_dist * 1.15
            
            if altitude <= safe_margin:
                return "ACTIVATE_RETRO_ROCKETS"
                
        else: # Ay Çekimi (g_net < 0)
            # Ay'a düşerken hız (vel_y) pozitiftir
            speed_upward = vel_y
            if speed_upward < 1.0: return "STABLE"
            
            local_g_moon = abs(g_net)
            max_accel = (thrust_max / mass) - local_g_moon
            if max_accel <= 0: return "ACTIVATE_RETRO_ROCKETS"
            
            braking_dist = (speed_upward ** 2) / (2.0 * max_accel)
            safe_margin = braking_dist * 1.15
            
            dist_to_moon = self.D_moon - altitude
            if dist_to_moon <= safe_margin:
                return "ACTIVATE_RETRO_ROCKETS"
                
        return "STABLE"

    def calculate_atmospheric_density(self, altitude):
        """
        rho = rho_0 * e^(-h / H)
        rho_0 = 1.225 kg/m^3 (sea level density)
        H = 8500 m (scale height)
        """
        if altitude < 0: return 1.225
        if altitude > 100000: return 0.0
        
        rho_0 = 1.225
        scale_height = 8500.0
        return rho_0 * math.exp(-altitude / scale_height)

    def calculate_dynamic_pressure(self, rho, velocity_magnitude):
        """
        q = 1/2 * rho * v^2   (in Pascals)
        """
        return 0.5 * rho * (velocity_magnitude ** 2)

    def calculate_acceleration_2d(self, thrust_n, total_mass, pitch_deg, vel_x, vel_y, rho, altitude, area_m2=15.0, cd=0.4):
        """
        Calculates ax, ay considering Thrust, Gravity (Newtonian), and Aerodynamic Drag.
        pitch_deg: 90 is straight UP. 0 is horizontal RIGHT.
        """
        if total_mass <= 0:
            return 0.0, 0.0, 0.0
            
        pitch_rad = math.radians(pitch_deg)
        
        # Thrust components
        thrust_x = thrust_n * math.cos(pitch_rad)
        thrust_y = thrust_n * math.sin(pitch_rad)
        
        # Velocity magnitude
        vel_mag = math.sqrt(vel_x**2 + vel_y**2)
        
        # Dynamic Pressure & Drag calculation
        q = self.calculate_dynamic_pressure(rho, vel_mag)
        drag_force = q * cd * area_m2
        
        # Drag opposes velocity vector
        if vel_mag > 0:
            drag_x = -drag_force * (vel_x / vel_mag)
            drag_y = -drag_force * (vel_y / vel_mag)
        else:
            drag_x = 0.0
            drag_y = 0.0
            
        # Net forces with Newtonian Gravity
        local_g = self.get_gravity(altitude)
        f_x = thrust_x + drag_x
        f_y = thrust_y + drag_y - (total_mass * local_g)
        
        ax = f_x / total_mass
        ay = f_y / total_mass
        
        return ax, ay, q

    def calculate_eco_impact(self, thrust_n, duration_dt):
        if thrust_n <= 0:
            return {"noise_db": 45.0, "carbon_kg": 0.0}
            
        noise = 45.0 + 10 * math.log10(thrust_n + 1)
        carbon = (thrust_n * 0.0005) * duration_dt
        
        return {"noise_db": noise, "carbon_kg": carbon}

    def check_structural_failure(self, environment, q, dt):
        """
        Returns True if the rocket fails (explodes) due to weather and aerodynamic stress (Max-Q).
        """
        # Aerodynamic stress (q > 45,000 Pascals is very critical)
        failure_chance = 0.0
        
        if q > 40000.0:
            # Over-stressing the hull
            failure_chance += 0.002 * ((q - 40000.0) / 1000.0)
            
        wind = environment.get("wind_speed", 0)
        weather = environment.get("weather", "CLEAR")
        temp = environment.get("temperature", 20)
        
        # Wind shear adds structural failure chance if dynamic pressure is already high
        if q > 15000.0:
            if wind > 40:
                failure_chance += 0.001 * (wind - 40)
            if wind > 70:
                failure_chance += 0.005 * (wind - 60)
                
        # Thunderstorm risks (lightning strike resets avionics / blows up)
        if weather == "THUNDERSTORM":
            failure_chance += 0.0005
            
        # Extreme temperatures
        if temp < -20 or temp > 50:
            failure_chance += 0.0002

        # Scale by dt so probability is time-independent per second (roughly)
        if random.random() < failure_chance * dt:
            return True
            
        return False
