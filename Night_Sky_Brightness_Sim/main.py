import numpy as np
import pandas as pd
import time
import csv
import os
from datetime import timedelta
from start_data import get_time
from astropy.coordinates import SkyCoord, EarthLocation, AltAz
from astropy.time import Time
import astropy.units as u 
from start_data import get_starsdata, generate_dome,get_FOV, RA_TO_AZI, get_visible_stars, get_stars_in_fov,get_photons_per_star
from skycalc_skyglowcli import skyglow
from artificial_glow import total_contribution, get_nodes_in_fov, mean_radiance, Total_Magnitude
from fov_fuctions import get_circular_fov, get_radiance_fov
from interfaz_data import get_parameters
from plot_graficas import get_graphics, update_graphics


table = pd.read_excel("hipparcos_catalog.xlsx") #Obtiene el catalogo HIpparcos
ra_rad,dec_rad,Vmag = get_starsdata(table) # Obtiene y filtra los data de estrellas

zeniths = np.linspace(0, np.pi/2, 50) # 0 to 90 degrees
azimuths = np.linspace(0, 2*np.pi, 50) # 0 to 360 degrees
luminance,plotter = generate_dome(zeniths, azimuths) #Crea los parametros para el domo

p = get_parameters()

ciudades = p['ciudades']
grid_resolution = 200
zenith_nodes = np.linspace(0,90,grid_resolution); azimuth_nodes = np.linspace(0,360,grid_resolution)
azimuth_grid, zenith_grid = np.meshgrid(azimuth_nodes,zenith_nodes)

L = total_contribution(zenith_grid, azimuth_grid, ciudades, t=p['t'], g=p['g'])

theta_max = p['theta_max']; theta_dir = p['theta_dir']; phi_dir = p['phi_dir'] 
theta_max_2 = p['theta_max_2']; theta_dir_2 = p['theta_dir_2']; phi_dir_2 = p['phi_dir_2']
fov_1, fov_2 = get_FOV(theta_max,theta_dir,phi_dir, theta_max_2,theta_dir_2,phi_dir_2) #Obtiene los Fov, los cuales serviran como base para los sensores simulados

#Obtiene de la interfaz los datos que no cambiaran durante la simulación
dt = get_time(p['usar_local'], p['fecha'], p['offset'])
start_time = get_time(p['usar_local'], p['fecha'], p['offset'])
start_clock = time.monotonic()
date_text = dt.strftime("%Y-%m-%d %H:%M:%S UTC")
date_cli   = dt.strftime("%Y-%m-%dT%H:%M:%S")
lat = np.deg2rad(p['lat'])
lon = np.deg2rad(p['lon'])
duration = p['Duration']
frecuency = p['Frecuency']
#Genera un archivo csv en blanco,con los encabezados para guardar los datos obtenidos por iteración
Simulation_data_csv = f"simulation_{start_time.strftime('%Y%m%d_%H%M%S')}.csv"
encabezados = [
    "iteracion",
    "tiempo_time_passed_s",
    "fecha_utc",
    "latitud",
    "longitud",
    "zenith_fov1_deg",
    "azimuth_fov1_deg",
    "apertura_fov1_deg",
    "estrellas_fov1",
    "magnitud_fov1",
    "zenith_fov2_deg",
    "azimuth_fov2_deg",
    "apertura_fov2_deg",
    "estrellas_fov2",
    "magnitud_fov2",
    "star_flux1"
    "star_flux2"
    "sky_flux_natural",
    "radiancia_art_fov1",
    "radiancia_art_fov2"
]

with open(Simulation_data_csv, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(encabezados)

def save_row_csv(iteracion, time_passed_s, date_text, p, count, mag1, count_2, mag2, star_flux1, star_flux2, sky_flux, rad_art1, rad_art2):
    with open(Simulation_data_csv, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            iteracion,
            round(time_passed_s, 3),
            date_text,
            p['lat'],
            p['lon'],
            theta_dir,
            phi_dir,
            theta_max,
            int(count),
            round(float(mag1), 5),
            theta_dir_2,
            phi_dir_2,
            theta_max_2,
            int(count_2),
            round(float(mag2), 5),
            float(star_flux1),
            float(star_flux2),
            float(sky_flux),
            float(rad_art1),
            float(rad_art2)
        ])
#Genera una carpeta para guardar las graficas por iteración
carpeta_graficos = f"graphics_{start_time.strftime('%Y%m%d_%H%M%S')}"
if p['graphics']:
    os.makedirs(carpeta_graficos, exist_ok=True)

def save_fov_plots(iteration):
    if not p['graphics']:
        return
    # :04d numera como 0000, 0001, 0002... para que se ordenen bien en la carpeta
    ruta_estrellas = os.path.join(carpeta_graficos, f"iter_{iteration:04d}_stars.png")
    ruta_radiancia = os.path.join(carpeta_graficos, f"iter_{iteration:04d}_radiance.png")

    graphics["canvas1"].figure.savefig(ruta_estrellas, dpi=150, bbox_inches="tight")
    graphics["canvas2"].figure.savefig(ruta_radiancia, dpi=150, bbox_inches="tight")


#Comienzo del loop

def state(dt):

    date_text = dt.strftime("%Y-%m-%d %H:%M:%S UTC")#Guarda los tiempos para cumplir la frecuencia de iteración y terminar el loop
    date_cli  = dt.strftime("%Y-%m-%dT%H:%M:%S")
    stars = RA_TO_AZI(ra_rad, dec_rad, lat, lon, dt) # Convierte  en azimuth y zenith
    zenith_star, azimuth_star = stars.radec_to_zenith_azimuth() # Obtiene las ubicaciones de las estrellas en zenith y azimuth
    x,y,z,sizes,visible = get_visible_stars(zenith_star,azimuth_star,Vmag) # Obtiene las coordenadas cartesianas de las estrellas, sus tamaños y las estrellas que son visibles (media esfera)
    v_fov_1, v_fov_2, v_stars, inside1, inside2, count, count_2 = get_stars_in_fov(fov_1,fov_2,x,y,z) #Obtiene las estrellas dentro de los FOV
    #Busca un punto medio entre ambos FOV para pedir los datos al CLI de Skycalc
    theta_mean = (theta_dir + theta_dir_2)/2
    Alt_mean = 90.0 - theta_mean
    #Proteccion para casos donde un FOV este en 358° y el otro en 3°
    az_rad_1, az_rad_2 = np.deg2rad(phi_dir), np.deg2rad(phi_dir_2)
    az_prom = np.rad2deg(np.arctan2(np.sin(az_rad_1) + np.sin(az_rad_2), np.cos(az_rad_1) + np.cos(az_rad_2))) % 360.0
    #Datos para el CLI de Skycalc
    Location = EarthLocation(lat=p['lat'] * u.deg, lon=p['lon'] * u.deg)
    astropy_time = Time(dt)
    #Genera un objeto que maneja las unidades usadas por skycalc, para generar un .fits relativas a la posición del observador
    coord_altaz = SkyCoord(alt=Alt_mean * u.deg, az=az_prom * u.deg, frame=AltAz(obstime=astropy_time, location=Location))
    #Lo traduce a un mapa en ICRS, coordenadas fijas para las estrellas
    coords_icrs = coord_altaz.icrs

    n0_total, sky_flux = skyglow(coords_icrs.ra.deg, coords_icrs.dec.deg, date_cli, lat=p['lat'], lon=p['lon']) #Calcula el valor de fotones de una estrella 0 en V, y obtiene el flujo de fotones del cielo [ph/s/m^2/arcsec^2]

    #Obtiene el flujo en cada FOV
    total_flux_stars1 = get_photons_per_star(visible, inside1, n0_total, Vmag, fov_1) 
    total_flux_stars2 = get_photons_per_star(visible, inside2, n0_total, Vmag, fov_2)

    #Aporte de contaminación artificial

    inside_nodes_1, inside_nodes_2 = get_nodes_in_fov(fov_1,fov_2,zenith_grid,azimuth_grid)

    mean_radiance1 = mean_radiance(L, inside_nodes_1, zenith_grid, azimuth_grid)
    mean_radiance2 = mean_radiance(L, inside_nodes_2, zenith_grid, azimuth_grid)

    #Radiancia total del cielo nocturno 

    L_total_fov_1 = total_flux_stars1 + sky_flux + mean_radiance1
    L_total_fov_2 = total_flux_stars2 + sky_flux + mean_radiance2

    Total_Magnitude_1,Total_Magnitude_2 = Total_Magnitude(L_total_fov_1, L_total_fov_2, n0_total)

    print("\n================ DETALLE DE RADIANCIA FOV 1 ================")
    print(f"Estrellas (promediadas):  {total_flux_stars1:.4e} ph/s/m^2/arcsec^2")
    print(f"Cielo Natural (SkyCalc):  {sky_flux:.4e} ph/s/m^2/arcsec^2")
    print(f"Cielo Artificial:         {mean_radiance1:.4e} ph/s/m^2/arcsec^2")
    print(f"RADIANCIA TOTAL FOV 1:    {L_total_fov_1:.4e} ph/s/m^2/arcsec^2")
    print(f"Magnitud Detectada por el sensor:    {Total_Magnitude_1:.5f} Mag / arcsec^2")
    print(f"Fecha Usada: {date_text}")

    print("\n================ DETALLE DE RADIANCIA FOV 2 ================")
    print(f"Estrellas (promediadas):  {total_flux_stars2:.4e} ph/s/m^2/arcsec^2")
    print(f"Cielo Natural (SkyCalc):  {sky_flux:.4e} ph/s/m^2/arcsec^2")
    print(f"Cielo Artificial:         {mean_radiance2:.4e} ph/s/m^2/arcsec^2")
    print(f"RADIANCIA TOTAL FOV 2:    {L_total_fov_2:.4e} ph/s/m^2/arcsec^2")
    print(f"Magnitud Detectada por el sensor:    {Total_Magnitude_2:.5f} Mag / arcsec^2")
    print(f"Fecha Usada: {date_text}")

    #Obtiene los datos del FOV para realizar la grafica
    x_fov_1,y_fov_1,x_fov_2,y_fov_2 = get_circular_fov(fov_1,fov_2,v_fov_1,v_fov_2,v_stars,inside1,inside2)

    ############################## FOV mapa de calor ############################
    #Obtiene los FOV de radiancia junto con los mapa de colores
    vmag_sel_1,vmag_sel_2,heatmap_smoothed_1,heatmap_smoothed_2,bounds = get_radiance_fov(inside1,inside2,Vmag[visible],x_fov_1,y_fov_1,x_fov_2,y_fov_2)
    #Modifica los mapas de colores para mostrar irradiancia (fotones/s*m^2)
    heatmap_smoothed_1 = heatmap_smoothed_1 * n0_total
    heatmap_smoothed_2 = heatmap_smoothed_2 * n0_total

    return (x_fov_1, y_fov_1, x_fov_2, y_fov_2, sizes, inside1, inside2, count, count_2, date_text, heatmap_smoothed_1, heatmap_smoothed_2, bounds, Total_Magnitude_1, Total_Magnitude_2, total_flux_stars1, total_flux_stars2, sky_flux, mean_radiance1, mean_radiance2)
#Obtiene los datos de la iteración
(x_fov_1, y_fov_1, x_fov_2, y_fov_2, sizes, inside1, inside2, count, count_2, date_text, heatmap_smoothed_1, 
 heatmap_smoothed_2, bounds, Total_Magnitude_1, Total_Magnitude_2, total_flux_stars1, total_flux_stars2, sky_flux, mean_radiance1, mean_radiance2) = state(start_time)
#Guarda los datos de la iteración 
actual_iteration = 0
save_row_csv(actual_iteration, 0.0, date_text, p,
    count, Total_Magnitude_1, count_2, Total_Magnitude_2, total_flux_stars1, 
    total_flux_stars2, sky_flux, mean_radiance1, mean_radiance2
)
#Genera las graficas de de los FOV y las curvas de magnitud superficial
graphics = get_graphics(
    x_fov_1, x_fov_2, y_fov_1, y_fov_2, sizes, inside1, inside2,
    theta_dir, theta_dir_2, phi_dir_2, theta_max_2, count_2,
    phi_dir, theta_max, count, date_text, p,
    heatmap_smoothed_1, heatmap_smoothed_2, bounds,
    Total_Magnitude_1, Total_Magnitude_2
)
#Guarda cada iteración
save_fov_plots(actual_iteration)

duration_seg = float(duration)
frecuency_ms = int(float(frecuency) * 1000)

def start_cycle():
    #Funcion para comenzar las iteraciones de la simulación
    global actual_iteration
    time_passed = time.monotonic() - start_clock
    if time_passed >= duration_seg:
        print("Simulation ended correctly.")
        return

    t_inicio_paso = time.monotonic()
    dt_actual = start_time + timedelta(seconds=time_passed)
    #Obtiene los datos actualizados
    (x_fov_1, y_fov_1, x_fov_2, y_fov_2, sizes, inside1, inside2, count, count_2, date_text, heatmap_smoothed_1, heatmap_smoothed_2, _, 
     Total_Magnitude_1, Total_Magnitude_2, total_flux_stars1, total_flux_stars2, sky_flux, mean_radiance1, mean_radiance2) = state(dt_actual)
    
    #Actualiza las graficas
    update_graphics(
        graphics, x_fov_1, y_fov_1, x_fov_2, y_fov_2, sizes, inside1, inside2,
        count, count_2, date_text, p, theta_dir, phi_dir, theta_max,
        theta_dir_2, phi_dir_2, theta_max_2,
        heatmap_smoothed_1, heatmap_smoothed_2, Total_Magnitude_1, Total_Magnitude_2, time_passed)

    actual_iteration += 1
    save_row_csv(
        actual_iteration, time_passed, date_text, p,
        count, Total_Magnitude_1, count_2, Total_Magnitude_2, total_flux_stars1, 
        total_flux_stars2, sky_flux, mean_radiance1, mean_radiance2
    )

    save_fov_plots(actual_iteration)

    #Considera la tardanza en obtener el archivo de sky_calc y el tiempo de dibujo de las graficas
    delay_ms = int((time.monotonic() - t_inicio_paso) * 1000)
    graphic_time_ms = max(10, frecuency_ms - delay_ms)
    graphics["root"].after(graphic_time_ms, start_cycle)

graphics["root"].after(frecuency_ms, start_cycle)
graphics["root"].mainloop()