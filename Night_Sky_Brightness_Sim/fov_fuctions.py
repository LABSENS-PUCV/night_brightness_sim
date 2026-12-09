import numpy as np
from scipy.ndimage import gaussian_filter

def get_circular_fov (fov_1,fov_2,v_fov_1,v_fov_2,v_stars,inside_1,inside_2):

    v_sel_1 = v_stars[inside_1]
    v_sel_2 = v_stars[inside_2]
    
    def get_orthonormal_base(v_fov):
        ref = np.array([0.0, 0.0, 1.0])
        if np.isclose(np.abs(np.dot(v_fov, ref)), 1.0):
            ref = np.array([1.0, 0.0, 0.0])

        u = np.cross(v_fov, ref)
        u /= np.linalg.norm(u)

        v = np.cross(v_fov, u)
        v /= np.linalg.norm(v)
        return u, v

# Bases ortonormales
    u_1, v_1 = get_orthonormal_base(v_fov_1)
    u_2, v_2 = get_orthonormal_base(v_fov_2)

    # Proyección FOV 1
    cos_theta_1 = np.clip(v_sel_1 @ v_fov_1, -1.0, 1.0)
    theta_1 = np.arccos(cos_theta_1)
    x_dir_1 = v_sel_1 @ u_1
    y_dir_1 = v_sel_1 @ v_1

    sin_theta_1 = np.sin(theta_1)
    scale_1 = np.where(sin_theta_1 > 1e-10, (theta_1 / fov_1.theta_max) / sin_theta_1, 0.0)

    x_fov_1 = scale_1 * x_dir_1
    y_fov_1 = scale_1 * y_dir_1

    # Proyección FOV 2
    cos_theta_2 = np.clip(v_sel_2 @ v_fov_2, -1.0, 1.0)
    theta_2 = np.arccos(cos_theta_2)
    x_dir_2 = v_sel_2 @ u_2
    y_dir_2 = v_sel_2 @ v_2

    sin_theta_2 = np.sin(theta_2)
    scale_2 = np.where(sin_theta_2 > 1e-10, (theta_2 / fov_2.theta_max) / sin_theta_2, 0.0)
    x_fov_1 = scale_1 * x_dir_1
    y_fov_1 = scale_1 * y_dir_1
    x_fov_2 = scale_2 * x_dir_2
    y_fov_2 = scale_2 * y_dir_2
    return x_fov_1, y_fov_1,x_fov_2,y_fov_2

def get_radiance_fov(inside_1,inside_2,Vmag_180,x_fov_1,y_fov_1,x_fov_2,y_fov_2):

    vmag_sel_1 = Vmag_180[inside_1]
    vmag_sel_2 = Vmag_180[inside_2]

    flux_1 = 10 ** (-0.4 * vmag_sel_1)
    flux_2 = 10 ** (-0.4 * vmag_sel_2)

    # --- Configuración de la cuadrícula para el FOV 1 ---
    grid_size = 300
    bounds = [-1.1, 1.1]

    heatmap_1, _, _ = np.histogram2d(x_fov_1, y_fov_1, bins=grid_size, range=[bounds, bounds], weights=flux_1)
    heatmap_2, _, _ = np.histogram2d(x_fov_2, y_fov_2, bins=grid_size, range=[bounds, bounds], weights=flux_2)

    heatmap_smoothed_1 = gaussian_filter(heatmap_1, sigma=2.0)
    heatmap_smoothed_2 = gaussian_filter(heatmap_2, sigma=2.0)

    Y, X = np.ogrid[:grid_size, :grid_size]
    center = grid_size / 2
    r_pixel = (1.0 / 1.1) * (grid_size / 2)
    mask = (X - center)**2 + (Y - center)**2 > r_pixel**2
    heatmap_smoothed_1[mask] = np.nan  # np.nan no se grafica, dejando ver el fondo negro
    heatmap_smoothed_2[mask] = np.nan

    return vmag_sel_1,vmag_sel_2,heatmap_smoothed_1,heatmap_smoothed_2,bounds