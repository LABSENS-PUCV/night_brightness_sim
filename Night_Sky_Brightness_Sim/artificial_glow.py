import numpy as np

def air_mass(zenith):
#Obtiene la masa de aire para cada punto del vector zenith (0 = zenith, 90 = horizonte)
    z_clipped = np.clip(zenith, 0.0, 90.0)
    zt = np.radians(z_clipped) 
    sin_h = np.cos(zt)
    M = (2.0016)/(sin_h + np.sqrt(sin_h**2 + 0.003147)) #Masa de aire relativa
    return M 

def air_transmission(zenith, t):
#Calculo de la transmision atmosferica, utilizando el zenith a medir y el parametro t

    M = air_mass(zenith)
    M_horizon = air_mass(90)

    TF = np.empty_like(M, dtype = float)
    mask = np.abs(M-M_horizon) > 1e-6#Se asegura de verificar si se genera una división por 0
    TF[mask] = (M[mask]/(M_horizon-M[mask])*(np.exp(-M[mask]*t)-np.exp(-M_horizon*t))) # Obtencion de la transmisión
    TF[~mask] = M_horizon*t*np.exp(-M_horizon*t) #Caso especial donde M ≈ M_horizon, evita la división por 0
    return TF

def looking_vector(zenith_deg, azimuth_deg):
#Conversión de la dirección angular a un vector cartesiano para el calculo de distancias entre observador, punto observado y posición de ciudades

    zenith = np.radians(zenith_deg)
    azimuth = np.radians(azimuth_deg)

    x = np.sin(zenith) * np.cos(azimuth)
    y = np.sin(zenith) * np.sin(azimuth)
    z = np.cos(zenith)

    return np.array([x, y, z])

def scattering_angle(zenith_obs, azimuth_obs, zenith_fuente, azimuth_fuente):
#Obtencion del angulo de dispersion entre el punto observado y la fuente de luz

    x_obs, y_obs, z_obs = looking_vector(zenith_obs, azimuth_obs) #Obtención vector observado
    x_src, y_src, z_src = looking_vector(zenith_fuente, azimuth_fuente) # Obtención vector fuente
    cos_theta = (x_obs*x_src + y_obs*y_src + z_obs*z_src) #Producto escalar entre vectores
    cos_theta = np.clip(cos_theta, -1.0, 1.0) #Protección ante fallos en decimales (valores fuera del rango [-1,1])
    theta = np.degrees(np.arccos(cos_theta)) #Obtención del angulo

    return theta

def fase_function(theta_deg,g):
#Función de fase de Henyey-Greenstein, se utiliza "g", la cual controla como se distribuye la luz dispersada angularmente

    theta = np.radians(theta_deg)
    P_num = 1 -g**2 #Numerador
    P_dem = 4*np.pi*((1+g**2-2*g*np.cos(theta)))**1.5 #Denominador

    return P_num / P_dem


def city_apport(zenith_malla, azimuth_malla, ciudad, t, g, t_ref=0.15, g_ref=0.70):
    M_horizon = air_mass(90.0)
    L_horizonte = ciudad["intensidad"]

    # F0 queda anclado a las condiciones despejadas de referencia de get_city_radiance
    F0 = (
        L_horizonte *
        (4.0 * np.pi / (M_horizon * t_ref)) *
        ((1.0 - g_ref) ** 2 / (1.0 + g_ref)) *
        np.exp(M_horizon * t_ref)
    )

    # t y g actuales controlan únicamente cómo la atmósfera dispersa y atenúa esa luz
    theta = scattering_angle(zenith_malla, azimuth_malla, 90.0, ciudad["azimuth"])
    fase = fase_function(theta, g)
    tf = air_transmission(zenith_malla, t)

    return F0 * fase * tf

def total_contribution(zenith_grid, azimuth_grid, ciudades, t, g, t_ref=0.15, g_ref=0.70):
    L = np.zeros_like(zenith_grid, dtype=float)
    for ciudad in ciudades:
        L += city_apport(zenith_grid, azimuth_grid, ciudad, t, g, t_ref=t_ref, g_ref=g_ref)
    return L

def get_nodes_in_fov(fov_1,fov_2, zenith_grid, azimuth_grid):
#Calcula el efecto que tiene la contaminación artificial en el FOV

    v_nodes = looking_vector(zenith_grid,azimuth_grid) #Vector para cada nodo
    #Vector central del FOV
    v_fov_1 = fov_1.get_direction_vector() 
    v_fov_2 = fov_2.get_direction_vector()

    cos_theta_1 = (v_nodes[0] * v_fov_1[0] + v_nodes[1] * v_fov_1[1] + v_nodes[2] * v_fov_1[2])
    cos_theta_1 = np.clip(cos_theta_1, -1.0, 1.0)
    cos_theta_2 = (v_nodes[0] * v_fov_2[0] + v_nodes[1] * v_fov_2[1] + v_nodes[2] * v_fov_2[2])
    cos_theta_2 = np.clip(cos_theta_2, -1.0, 1.0) #Evita valores fuera de rango  
    #Angulo entre cada nodo y el centro del FOV
    theta_1 = np.arccos(cos_theta_1)
    theta_2 = np.arccos(cos_theta_2) 

    inside_1 = theta_1 <= fov_1.theta_max
    inside_2 = theta_2 <= fov_2.theta_max 

    return inside_1, inside_2

def mean_radiance(L, inside_fov, zenith_grid, azimuth_grid):
    # Proteccion si ningun nodo cae dentro del FOV (evita division por cero)
    if not np.any(inside_fov):
        return 0.0
    
    zenith_rad = np.radians(zenith_grid)

    dz = np.abs(np.radians(zenith_grid[1, 0] - zenith_grid[0, 0]))
    dphi = np.abs(np.radians(azimuth_grid[0, 1] - azimuth_grid[0, 0])) 
    delta_omega = np.sin(zenith_rad) * dz * dphi
    # Filtrado de nodos dentro del FOV
    L_fov = L[inside_fov]
    omega_fov = delta_omega[inside_fov]
    # Promedio 
    L_mean = np.sum(L_fov * omega_fov) / np.sum(omega_fov)
    
    return L_mean


def get_city_radiance(R, distancia_km, tau=0.015):
    
    Conver_Factor = 6.51e5 
    photons = R * Conver_Factor
    
    # 2. Factor de acoplamiento atmosferico y distancia (alpha)
    if distancia_km < 2.0:
        alpha = 1e-3 / (1.0 + distancia_km)
    else:
        # Ley de decaimiento por dispersion y extincion
        alpha = (1e-4 / (1.0 + (distancia_km / 2.0)**1.5)) * np.exp(-tau * distancia_km)
        
    # 3. Radiancia efectiva en el horizonte
    L_horizonte = photons * alpha
    
    return L_horizonte


def Total_Magnitude(L_photons_1,L_photons_2, n0_total):
#Conversion de los valores sumados a Magnitud / Arcsec^2
    return -2.5 * np.log10(L_photons_1 / n0_total), -2.5 * np.log10(L_photons_2 / n0_total)

