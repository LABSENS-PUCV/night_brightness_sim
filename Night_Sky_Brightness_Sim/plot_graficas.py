from matplotlib.patches import Circle
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import tkinter as tk
from tkinter import ttk

def get_graphics(x_fov_1, x_fov_2, y_fov_1, y_fov_2, sizes, inside1, inside2, theta_dir, theta_dir_2, phi_dir_2, theta_max_2, count_2, phi_dir, theta_max, count, 
                 date_text, p, heatmap_smoothed_1,heatmap_smoothed_2, bounds, Magnitud_total_1, Magnitud_total_2):
    root_figure = tk.Tk()
    root_figure.title("Real time FOV simulation")

    notebook = ttk.Notebook(root_figure)
    notebook.pack(fill="both", expand=True)

    # Pestaña 1: Vista de estrellas
    tab1 = ttk.Frame(notebook)
    notebook.add(tab1, text="Stars in FOV")

    fig_1 = Figure(figsize=(12, 6))
    ax_star1 = fig_1.add_subplot(1, 2, 1)
    ax_star1.scatter(x_fov_1, y_fov_1, s=sizes[inside1]*300, color="white")
    ax_star1.set_facecolor("black")
    ax_star1.set_aspect("equal")
    ax_star1.set_title("FOV 1 View")
    circle = Circle((0,0), 1, color='white', fill=False)
    ax_star1.add_artist(circle)
    ax_star1.set_xticks([])
    ax_star1.set_yticks([])
    ax_star1.set_xlim(-1.05, 1.05)
    ax_star1.set_ylim(-1.05, 1.05)
    ax_star1.text(0.97,0.03,f"Zenith Angle: {theta_dir}° \nAzimuth: {phi_dir}°, \nAperture: {theta_max}° \nStars in FOV: {count}" , 
            transform=ax_star1.transAxes, color="white", fontsize=8, ha="right", va="bottom")
    ax_star1.text(0.01,0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax_star1.transAxes, color="white", fontsize=8, ha="left", va="top") 

    ax_star2 = fig_1.add_subplot(1, 2, 2)
    ax_star2.scatter(x_fov_2, y_fov_2, s=sizes[inside2]*300, color="white")
    ax_star2.set_facecolor("black")
    ax_star2.set_aspect("equal")
    ax_star2.set_title("FOV 2 View")
    circle = Circle((0,0), 1, color='white', fill=False)
    ax_star2.add_artist(circle)
    ax_star2.set_xticks([])
    ax_star2.set_yticks([])
    ax_star2.set_xlim(-1.05, 1.05)
    ax_star2.set_ylim(-1.05, 1.05)
    ax_star2.text(0.97,0.03,f"Zenith Angle: {theta_dir_2}° \nAzimuth: {phi_dir_2}° \nAperture: {theta_max_2}° \nStars in FOV: {count_2}", 
         transform=ax_star2.transAxes, color="white", fontsize= 8, ha="right", va="bottom")
    ax_star2.text(0.01,0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax_star2.transAxes, color="white", fontsize=8, ha="left", va="top") 

    canvas1 = FigureCanvasTkAgg(fig_1, master=tab1)
    canvas1.get_tk_widget().pack(fill="both", expand=True)
    tab2 = ttk.Frame(notebook)
    notebook.add(tab2, text="Radiance in FOV")
    
    fig_2 = Figure(figsize=(12, 8))
    gs = fig_2.add_gridspec(2,2,height_ratios = [2.2, 1], hspace=0.25, wspace=0.15)



    ax_radiance_1 = fig_2.add_subplot(gs[0, 0])
    ax_radiance_1.set_facecolor("black")
    ax_radiance_1.set_aspect("equal")
    ax_radiance_1.set_title("FOV 1 View (Stellar Irradiance)")
    im1 = ax_radiance_1.imshow(heatmap_smoothed_1.T, extent=[bounds[0], bounds[1], bounds[0], bounds[1]], origin='lower', cmap='viridis')
    circle = Circle((0,0), 1, color='white', fill=False)
    ax_radiance_1.add_artist(circle)
    ax_radiance_1.set_xticks([])
    ax_radiance_1.set_yticks([])
    txt_rad1 = ax_radiance_1.text(0.97, 0.03, f"Zenith Angle: {theta_dir}° \nAzimuth: {phi_dir}° \nAperture: {theta_max}° \nSurface Brightness: {Magnitud_total_1:.3f} $Mag\\cdot ArcSec^{{-2}}$",
                                  transform=ax_radiance_1.transAxes, color="white", fontsize=6, ha="right", va="bottom"
)
    txt_rad1_top = ax_radiance_1.text(0.01,0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax_radiance_1.transAxes, color="white", fontsize=6, ha="left", va="top")
    cbar1 = fig_2.colorbar(im1, ax=ax_radiance_1, fraction=0.046, pad=0.04)
    cbar1.set_label(r"Irradiance [$ph \cdot s^{-1} \cdot m^{-2}$]")

    ax_radiance_2 = fig_2.add_subplot(gs[0, 1])
    ax_radiance_2.set_facecolor("black")
    ax_radiance_2.set_aspect("equal")
    ax_radiance_2.set_title("FOV 2 View (Stellar Irradiance)")
    im2 = ax_radiance_2.imshow(heatmap_smoothed_2.T, extent=[bounds[0], bounds[1], bounds[0], bounds[1]], origin='lower', cmap='viridis')
    circle = Circle((0,0), 1, color='white', fill=False)
    ax_radiance_2.add_artist(circle)
    ax_radiance_2.set_xticks([])
    ax_radiance_2.set_yticks([])
    txt_rad2 = ax_radiance_2.text(0.97, 0.03, f"Zenith Angle: {theta_dir_2}° \nAzimuth: {phi_dir_2}° \nAperture: {theta_max_2}° \nSurface Brightness: {Magnitud_total_2:.3f} $Mag\\cdot ArcSec^{{-2}}$",
                                  transform=ax_radiance_2.transAxes, color="white", fontsize=6, ha="right", va="bottom")
    txt_rad2_top = ax_radiance_2.text(0.01, 0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax_radiance_2.transAxes, color="white", fontsize=6, ha="left", va="top")
    cbar2 = fig_2.colorbar(im2, ax=ax_radiance_2, fraction=0.046, pad=0.04)
    cbar2.set_label(r"Irradiance [$ph \cdot s^{-1} \cdot m^{-2}$]")

    ax_mag = fig_2.add_subplot(gs[1, :])
    t_hist = []
    mag1_hist = []
    mag2_hist = []

    line_mag1, = ax_mag.plot(t_hist, mag1_hist, "-o", markersize=4, linewidth=1.5, label="FOV 1")
    line_mag2, = ax_mag.plot(t_hist, mag2_hist, "-s", markersize=4, linewidth=1.5, label="FOV 2")


    ax_mag.set_title("Surface Brightness Over Time")
    ax_mag.set_xlabel("Elapsed Time [s]")
    ax_mag.set_ylabel(r"Surface Brightness [$Mag \cdot ArcSec^{-2}$]")
    ax_mag.grid(True, linestyle="--", alpha=0.5)
    ax_mag.legend(loc="upper right")

    canvas2 = FigureCanvasTkAgg(fig_2, master=tab2)
    canvas2.get_tk_widget().pack(fill="both", expand=True)

    return {
        "root": root_figure,
        "canvas1": canvas1,
        "canvas2": canvas2,
        "ax_star1": ax_star1,
        "ax_star2": ax_star2,
        "im1": im1,
        "im2": im2,
        "txt_rad1": txt_rad1,
        "txt_rad2": txt_rad2,
        "txt_rad1_top": txt_rad1_top,
        "txt_rad2_top": txt_rad2_top,
        "ax_mag": ax_mag,
        "line_mag1": line_mag1,
        "line_mag2": line_mag2,
        "t_hist": t_hist,
        "mag1_hist": mag1_hist,
        "mag2_hist": mag2_hist,
        "skip_first": True,
    } 

def update_graphics(graphics, x_fov_1, y_fov_1, x_fov_2, y_fov_2, sizes, inside1, inside2, count, count_2, date_text, p, theta_dir, phi_dir, theta_max,
                    theta_dir_2, phi_dir_2, theta_max_2, heatmap_smoothed_1, heatmap_smoothed_2, Magnitud_total_1, Magnitud_total_2, time_passed):

    ax1 = graphics["ax_star1"]
    ax1.clear()
    ax1.scatter(x_fov_1, y_fov_1, s=sizes[inside1]*300, color="white")
    ax1.set_facecolor("black")
    ax1.set_aspect("equal")
    ax1.set_title("FOV 1 View")
    circle = Circle((0,0), 1, color='white', fill=False)
    ax1.add_artist(circle)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.set_xlim(-1.05, 1.05)
    ax1.set_ylim(-1.05, 1.05)
    ax1.text(0.97,0.03,f"Zenith Angle: {theta_dir}° \nAzimuth: {phi_dir}°, \nAperture: {theta_max}° \nStars in FOV: {count}" , 
            transform=ax1.transAxes, color="white", fontsize=8, ha="right", va="bottom")
    ax1.text(0.01,0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax1.transAxes, color="white", fontsize=8, ha="left", va="top")

    ax2 = graphics["ax_star2"]
    ax2.clear()
    ax2.scatter(x_fov_2, y_fov_2, s=sizes[inside2]*300, color="white")
    ax2.set_facecolor("black")
    ax2.set_aspect("equal")
    ax2.set_title("FOV 2 View")
    circle = Circle((0,0), 1, color='white', fill=False)
    ax2.add_artist(circle)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_xlim(-1.05, 1.05)
    ax2.set_ylim(-1.05, 1.05)
    ax2.text(0.97,0.03,f"Zenith Angle: {theta_dir_2}° \nAzimuth: {phi_dir_2}°, \nAperture: {theta_max_2}° \nStars in FOV: {count_2}" , 
            transform=ax2.transAxes, color="white", fontsize=8, ha="right", va="bottom")
    ax2.text(0.01,0.97, f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}", transform=ax2.transAxes, color="white", fontsize=8, ha="left", va="top")

    graphics["canvas1"].draw()

    #Radiance

    graphics["im1"].set_data(heatmap_smoothed_1.T)
    vmin_1 = np.nanmin(heatmap_smoothed_1)
    vmax_1 = np.nanmax(heatmap_smoothed_1)
    if np.isnan(vmin_1) or vmax_1 <= vmin_1:
        vmin_1, vmax_1 = 0.0, 1e-5
    graphics["im1"].set_clim(vmin=vmin_1, vmax=vmax_1)
    graphics["txt_rad1"].set_text(f"Zenith Angle: {theta_dir}° \nAzimuth: {phi_dir}° \nAperture: {theta_max}° \nSurface Brightness: {Magnitud_total_1:.3f} $Mag\\cdot ArcSec^{{-2}}$")
    graphics["txt_rad1_top"].set_text(f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}")
    graphics["im2"].set_data(heatmap_smoothed_2.T)
    vmin_2 = np.nanmin(heatmap_smoothed_2)
    vmax_2 = np.nanmax(heatmap_smoothed_2)
    if np.isnan(vmin_2) or vmax_2 <= vmin_2:
        vmin_2, vmax_2 = 0.0, 1e-5
    graphics["im2"].set_clim(vmin=vmin_2, vmax=vmax_2)
    graphics["txt_rad2"].set_text(f"Zenith Angle: {theta_dir_2}° \nAzimuth: {phi_dir_2}° \nAperture: {theta_max_2}° \nSurface Brightness: {Magnitud_total_2:.3f} $Mag\\cdot ArcSec^{{-2}}$")
    graphics["txt_rad2_top"].set_text(f"Date: {date_text} \nLatitude: {p['lat']} \nLongitude: {p['lon']}")
    
    
    graphics["t_hist"].append(float(time_passed))
    graphics["mag1_hist"].append(float(Magnitud_total_1))
    graphics["mag2_hist"].append(float(Magnitud_total_2))

    graphics["line_mag1"].set_data(graphics["t_hist"], graphics["mag1_hist"])
    graphics["line_mag2"].set_data(graphics["t_hist"], graphics["mag2_hist"])

    ax_mag = graphics["ax_mag"]
    ax_mag.relim()
    ax_mag.autoscale_view()

    graphics["canvas2"].draw()