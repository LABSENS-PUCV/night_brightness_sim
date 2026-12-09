import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
from sky_plotter import SkyPlotter
from sky_plotter import FOV
from glowdome import generate_glow
from sky_plotter import FOV

def get_starsdata(table):

    table.columns = table.columns.str.strip()
    #Se convierten los datos a formato numerico
    ra = pd.to_numeric(table['_RA.icrs'], errors='coerce')
    dec = pd.to_numeric(table['_DE.icrs'], errors='coerce')
    Vmag = pd.to_numeric(table["Vmag"], errors='coerce')

    #Elimina las estrellas que le faltan coordenadas o magnitud
    mask = (~ra.isna()) & (~dec.isna()) & (~Vmag.isna())
    #Aplica la mascara y transforma los arreglos a NumPy para acelerar calculos
    ra = ra[mask].to_numpy()
    dec = dec[mask].to_numpy()
    Vmag = Vmag[mask].to_numpy()
    #Convierte los angulos a radianes
    ra_rad = np.deg2rad(ra)
    dec_rad = np.deg2rad(dec)
    return ra_rad, dec_rad, Vmag

def generate_dome(zeniths, azimuths):
# 1. Create Synthetic Data (A simple "glow" in the sky)
    # Create a meshgrid to match the shapes expected by the class
    ZEN, AZ = np.meshgrid(zeniths, azimuths, indexing='ij')
    # Add a "bright spot" centered at zenith=0.4, azimuth=3.14
    luminance = generate_glow(ZEN,AZ,z0 = np.pi/2,a0 = 0)
    plotter = SkyPlotter(use_log=True, vmin=0.01, vmax=1.0)

    return luminance, plotter

def get_FOV(theta_max, theta_dir, phi_dir, theta_max2, theta_dir2, phi_dir2):
# Genera 2 fov dentro de la malla del domo, con el objetivo de generar las zonas "sensorizadas" a medir
    theta_max = np.deg2rad(theta_max)
    theta_dir = np.deg2rad(theta_dir)
    phi_dir = np.deg2rad(phi_dir)
    fov_1 = FOV(theta_max, theta_dir, phi_dir)

    theta_max2 = np.deg2rad(theta_max2)
    theta_dir2 = np.deg2rad(theta_dir2)
    phi_dir2 = np.deg2rad(phi_dir2)
    fov_2 = FOV(theta_max2, theta_dir2, phi_dir2)

    return fov_1, fov_2

def get_time(use_local_time=True, manual_time="", local_offset=0):
  #Selector y corrector para el uso de hora local o personalizada
    if use_local_time:
        # Obtiene la hora actual del sistema y la estandariza inmediatamente a UTC
        print("Usando hora actual del sistema (convertida a UTC).")
        return datetime.now(timezone.utc)
    
    else:
        try:
            #Verifica si la fecha usada esta en el formato correcto
            dt_usuario = datetime.strptime(manual_time, "%Y-%m-%d %H:%M:%S")
            zona_horaria_usuario = timezone(timedelta(hours=local_offset))           
            dt_usuario = dt_usuario.replace(tzinfo=zona_horaria_usuario) 
            dt_utc = dt_usuario.astimezone(timezone.utc)
            
            print(f"Fecha personalizada. Fecha ingresada: {dt_usuario} -> Convertida a UTC: {dt_utc}")
            return dt_utc
            
        except ValueError:
            print("Error: Formato no válido. Usa 'YYYY-MM-DD HH:MM:SS'.")
            print("Usando hora local")
            return datetime.now(timezone.utc)

class RA_TO_AZI:

    def __init__(self,ra_rad, dec_rad, lat, lon, dt):
        self.ra_rad = ra_rad
        self.dec_rad = dec_rad
        self.lat = lat
        self.lon = lon
        self.dt = dt
    
    def radec_to_zenith_azimuth(self):
    # Conversión a Tiempo Sideral Local
        JD = self.dt.timestamp()/86400.0 + 2440587.5
        GST = 280.46061837 + 360.98564736629*(JD - 2451545.0)
        GST = np.deg2rad(GST % 360)
        LST = GST + self.lon

    # Hour angle
        HA = LST - self.ra_rad

    # Elevación sobre el horizonte
        sin_alt = (
            np.sin(self.dec_rad)*np.sin(self.lat) + np.cos(self.dec_rad)*np.cos(self.lat)*np.cos(HA))
        alt = np.arcsin(sin_alt)

    # Azimut
        azimuth_star = np.arctan2(
            -np.sin(HA), np.tan(self.dec_rad)*np.cos(self.lat) - np.sin(self.lat)*np.cos(HA))
        azimuth_star = (azimuth_star + 2*np.pi) % (2*np.pi)

    # Zenith
        zenith_star = np.pi/2 - alt

        return zenith_star, azimuth_star

def get_visible_stars(zenith_star, azimuth_star, Vmag):

    #Obtiene las estrellas que se ven desde el punto de medición
    visible = zenith_star <= np.pi/2
    #Calcula un tamaño para las estrellas en base a magnitud (solo para los graficos)
    sizes = (10 ** (-0.4 * Vmag[visible]))
    #Filtra las estrellas visibles
    zenith_star = zenith_star[visible]
    azimuth_star = azimuth_star[visible]
    # Convierte las coordenadas de las estrellas para la grafica
    x = np.sin(zenith_star) * np.cos(azimuth_star)
    y = np.sin(zenith_star) * np.sin(azimuth_star)
    z = np.cos(zenith_star)

    return x, y, z, sizes, visible

def get_stars_in_fov(fov_1,fov_2,x,y,z):
    #vector direccion
    v_fov_1 = fov_1.get_direction_vector()
    v_fov2 = fov_2.get_direction_vector()

    #vector estrellas
    v_stars = np.column_stack((x, y, z))
    cos_theta_max = np.cos(fov_1.theta_max)
    cos_theta_max2 = np.cos(fov_2.theta_max)
    #Realiza el producto entre los vectores para obtener y filtrar las estrellas dentro del fov
    dots = v_stars @ v_fov_1
    inside = dots >= cos_theta_max
    dots = v_stars @ v_fov2
    inside2 = dots >= cos_theta_max2
    #Cuenta las estrellas dentro de cada FOV
    count = np.sum(inside)
    count2 = np.sum(inside2)
    return v_fov_1, v_fov2, v_stars, inside, inside2, count, count2

def get_photons_per_star(visible, inside, n0_total, Vmag, fov):
    #Obtencion de estrellas dentro del FOV
    v_mag = Vmag[visible]
    vmag_fov = v_mag[inside]

    #Obtencion del flujo de las estrellas [ph/s/m^2]
    flux_stars = n0_total * 10**(-0.4 * vmag_fov)
    Total_flux_ = np.sum(flux_stars) #Obtencion del flujo de las estrellas [ph/s/m^2]

    # Calculo del área angular del FOV
    omega_sr = 2 * np.pi * (1 - np.cos(fov.theta_max)) 
    area_arcsec2 = omega_sr * (206265**2)
    total_flux = Total_flux_ / area_arcsec2 #Obtencion del flujo en [ph/s/m^2/arcsec^2]

    return total_flux