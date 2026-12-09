import tkinter as tk
from tkinter import ttk, messagebox
from artificial_glow import get_city_radiance

def get_parameters():
    #Funcion principal de la interfaz
    root = tk.Tk() #Crea la ventana
    root.title("Parameters")
    root.resizable(False, False) #Impide la modificacion de tamaño, para evitar errores en el diseño
    
    notebook = ttk.Notebook(root)
    notebook.grid(row=0, column=0, padx=10, pady=5, sticky="nsew")

    tab_general = ttk.Frame(notebook)
    tab_ciudades = ttk.Frame(notebook)
    notebook.add(tab_general, text="General Parameters")
    notebook.add(tab_ciudades, text="Cities")
    
    
    # --- Variables de control ---
    usar_local_var = tk.IntVar(value=1) #Variable para ver si usar hora local o personalizada
    
    # --- Interfaz ---
    # 1. Marco de Tiempo
    frame_tiempo = ttk.LabelFrame(tab_general, text="Time Configuration", padding=10) #Recuadro para la fecha
    frame_tiempo.grid(row=0, column=0, padx=10, pady=5, sticky="ew") # Ubicacion del recuadro

    #Genera un selector para elegir una de las opciones de fecha
    ttk.Radiobutton(frame_tiempo, text="Use Local Time", variable=usar_local_var, value=1, command=lambda: toggle_tiempo()).grid(row=0, column=0, sticky="w")
    ttk.Radiobutton(frame_tiempo, text="Enter Manually", variable=usar_local_var, value=0, command=lambda: toggle_tiempo()).grid(row=1, column=0, sticky="w")

    #Genera el cuadro de texto para escribir la fecha en caso de elegir personalizado
    ttk.Label(frame_tiempo, text="Date/Hour (YYYY-MM-DD HH:MM:SS):").grid(row=2, column=0, sticky="w", pady=(5,0))
    entry_fecha = ttk.Entry(frame_tiempo, width=25)
    entry_fecha.insert(0, "")
    entry_fecha.grid(row=2, column=1, padx=5)

    #Genera el cuadro para el offset
    ttk.Label(frame_tiempo, text="UTC Time :").grid(row=3, column=0, sticky="w")
    entry_offset = ttk.Entry(frame_tiempo, width=10)
    entry_offset.insert(0, "")
    entry_offset.grid(row=3, column=1, sticky="w", padx=5)

    #Cambia el cuadro para poder escribir en caso de usarlo
    def toggle_tiempo():
        estado = "disabled" if usar_local_var.get() == 1 else "normal"
        entry_fecha.config(state=estado)
        entry_offset.config(state=estado)
    
    toggle_tiempo() # Inicializar estado

    #1.1. Duracion del experimento
    frame_duration = ttk.LabelFrame(tab_general, text="Iteration Parameters", padding=10)
    frame_duration.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
    #Tiempo de la simulación
    ttk.Label(frame_duration, text="Duration (s) :").grid(row=1,column=0, sticky="e")
    entry_duration = ttk.Entry(frame_duration, width=10)
    entry_duration.insert(0,"")
    entry_duration.grid(row=1,column=1,sticky="e",padx=5)
    #Frecuencia de iteración
    ttk.Label(frame_duration, text="Iteration Frequency (s) :").grid(row=2,column=0,sticky="e")
    entry_frecuency = ttk.Entry(frame_duration, width=10)
    entry_frecuency.insert(0,"")
    entry_frecuency.grid(row=2,column=1, sticky="e", padx=5)
    #Opcion para guardar los graficos
    save_graphics = tk.BooleanVar(value=False)
    chk_graficos = ttk.Checkbutton(
        frame_duration,
        text="Save graphics for all iterations(.png)",
        variable=save_graphics
    )
    chk_graficos.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

    # 2. Marco de Ubicación
    frame_ubi = ttk.LabelFrame(tab_general, text="Location (Decimal Degrees)", padding=10)
    frame_ubi.grid(row=2, column=0, padx=10, pady=5, sticky="ew")

    ttk.Label(frame_ubi, text="Latitude:").grid(row=0, column=0, sticky="w")
    entry_lat = ttk.Entry(frame_ubi, width=15)
    entry_lat.insert(0, "-33.0446586")
    entry_lat.grid(row=0, column=1, padx=5)

    ttk.Label(frame_ubi, text="Longitude:").grid(row=1, column=0, sticky="w")
    entry_lon = ttk.Entry(frame_ubi, width=15)
    entry_lon.insert(0, "-71.6137197")
    entry_lon.grid(row=1, column=1, padx=5)

    # 3. Marco de Sensores
    frame_sens = ttk.LabelFrame(tab_general, text="Sensors (Degrees)", padding=10)
    frame_sens.grid(row=3, column=0, padx=10, pady=5, sticky="ew")

    # Títulos columnas
    ttk.Label(frame_sens, text="Aperture").grid(row=0, column=1)
    ttk.Label(frame_sens, text="Zenith Angle").grid(row=0, column=2)
    ttk.Label(frame_sens, text="Azimuth").grid(row=0, column=3)

    # Sensor 1
    ttk.Label(frame_sens, text="Sensor 1:").grid(row=1, column=0, sticky="w")
    e_tmax1 = ttk.Entry(frame_sens, width=10); e_tmax1.insert(0, ""); e_tmax1.grid(row=1, column=1, padx=2)
    e_tdir1 = ttk.Entry(frame_sens, width=10); e_tdir1.insert(0, ""); e_tdir1.grid(row=1, column=2, padx=2)
    e_pdir1 = ttk.Entry(frame_sens, width=10); e_pdir1.insert(0, ""); e_pdir1.grid(row=1, column=3, padx=2)

    # Sensor 2
    ttk.Label(frame_sens, text="Sensor 2:").grid(row=2, column=0, sticky="w")
    e_tmax2 = ttk.Entry(frame_sens, width=10); e_tmax2.insert(0, ""); e_tmax2.grid(row=2, column=1, padx=2)
    e_tdir2 = ttk.Entry(frame_sens, width=10); e_tdir2.insert(0, ""); e_tdir2.grid(row=2, column=2, padx=2)
    e_pdir2 = ttk.Entry(frame_sens, width=10); e_pdir2.insert(0, ""); e_pdir2.grid(row=2, column=3, padx=2)

    # Imagen
    image = tk.PhotoImage(file="labsens.png")
    frame_image = ttk.LabelFrame(tab_general)
    frame_image.grid(row=4,column=0, padx=10, pady=5, sticky="ew")
    label = ttk.Label(frame_image,image=image)
    label.pack()

    # Segundo pestaña: Configuracion de ciudades

    frame_atm_c = ttk.LabelFrame(tab_ciudades, text="Atmospheric Parameters (Scattering)", padding=10)
    frame_atm_c.pack(fill="x", padx=10, pady=(10, 0))

    ttk.Label(frame_atm_c, text="t Parameter (turbidity):").grid(row=0, column=0, sticky="w", padx=(0, 5))
    entry_t = ttk.Entry(frame_atm_c, width=10)
    entry_t.insert(0, "0.2")
    entry_t.grid(row=0, column=1, padx=(0, 20))

    ttk.Label(frame_atm_c, text="g Parameter (asymmetry):").grid(row=0, column=2, sticky="w", padx=(0, 5))
    entry_g = ttk.Entry(frame_atm_c, width=10)
    entry_g.insert(0, "0.85")
    entry_g.grid(row=0, column=3)

    filas_widgets = []

    frame_city_data = ttk.Frame(tab_ciudades, padding=10)
    frame_city_data.pack(fill="x")

    ttk.Label(frame_city_data, text="City Quantity:").pack(side="left", padx=(0, 8))
    spin_ciudades = ttk.Spinbox(frame_city_data, from_=0, to=30, width=5)
    spin_ciudades.set(1)
    spin_ciudades.pack(side="left", padx=(0, 10))

    # Contenedor con scroll para no desbordar la ventana fija
    cont_scroll = ttk.Frame(tab_ciudades, padding=(10, 0))
    cont_scroll.pack(fill="both", expand=True)

    canvas_c = tk.Canvas(cont_scroll, height=270, highlightthickness=0)
    scroll_c = ttk.Scrollbar(cont_scroll, orient="vertical", command=canvas_c.yview)
    frame_tabla_c = ttk.Frame(canvas_c)

    frame_tabla_c.bind("<Configure>", lambda e: canvas_c.configure(scrollregion=canvas_c.bbox("all")))
    canvas_c.create_window((0, 0), window=frame_tabla_c, anchor="nw")
    canvas_c.configure(yscrollcommand=scroll_c.set)

    canvas_c.pack(side="left", fill="both", expand=True)
    scroll_c.pack(side="right", fill="y")

    def generar_filas_ciudades():
        for w in frame_tabla_c.winfo_children():
            w.destroy()
        filas_widgets.clear()

        try:
            n = int(spin_ciudades.get())
            if n < 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid number of cities.")
            return

        if n == 0:
            ttk.Label(frame_tabla_c, text="No cities. Sky with no artificial contamination").grid(row=0, column=0, pady=10)
            return

        for col, titulo in enumerate(["City Name", "Radiance (VIIRS)", "Distance [km]", "Azimuth [°]"]):
            ttk.Label(frame_tabla_c, text=titulo).grid(row=0, column=col, padx=5, pady=5)

        for i in range(n):
            e_nom = ttk.Entry(frame_tabla_c, width=14); e_nom.insert(0, f"City_{i+1}"); e_nom.grid(row=i+1, column=0, padx=4, pady=3)
            e_rad = ttk.Entry(frame_tabla_c, width=11); e_rad.insert(0, "46.14" if i == 0 else "0.0"); e_rad.grid(row=i+1, column=1, padx=4, pady=3)
            e_dis = ttk.Entry(frame_tabla_c, width=11); e_dis.insert(0, "10.0" if i == 0 else "20.0"); e_dis.grid(row=i+1, column=2, padx=4, pady=3)
            e_azi = ttk.Entry(frame_tabla_c, width=10); e_azi.insert(0, "150.0" if i == 0 else "0.0"); e_azi.grid(row=i+1, column=3, padx=4, pady=3)

            filas_widgets.append({"nombre": e_nom, "rad": e_rad, "dist": e_dis, "az": e_azi})

    ttk.Button(frame_city_data, text="Generate Cities", command=generar_filas_ciudades).pack(side="left")
    generar_filas_ciudades()  # Inicializa con 1 ciudad por defecto


    # --- Guardado de data y cierre ---
    data = {}
    def aceptar():
        data['usar_local'] = usar_local_var.get()
        
        # Si elegimos hora local, ignoramos las cajas de texto de fecha y offset
        if data['usar_local'] == 1:
            data['fecha'] = ""
            data['offset'] = 0
        else:
            data['fecha'] = entry_fecha.get()
            # Si por algún motivo borraron el número de offset, asumimos 0
            texto_offset = entry_offset.get().strip()
            if texto_offset == "":
                data['offset'] = 0
            else:
                data['offset'] = int(texto_offset)

        # Leer el resto de variables numéricas
        data['lat'] = float(entry_lat.get())
        data['lon'] = float(entry_lon.get())
        
        data['theta_max'] = float(e_tmax1.get())
        data['theta_dir'] = float(e_tdir1.get())
        data['phi_dir'] = float(e_pdir1.get())
        
        data['theta_max_2'] = float(e_tmax2.get())
        data['theta_dir_2'] = float(e_tdir2.get())
        data['phi_dir_2'] = float(e_pdir2.get())
        data['Duration'] = float(entry_duration.get())
        data['Frecuency'] = float(entry_frecuency.get())
        data['graphics'] = save_graphics.get()

        ciudades_lista = []
        try:
            data['t'] = float(entry_t.get())
            data['g'] = float(entry_g.get())

            for fila in filas_widgets:
                ciudades_lista.append({
                    "nombre": fila["nombre"].get().strip() or "Sin_nombre",
                    "intensidad": get_city_radiance(float(fila["rad"].get()), distancia_km=float(fila["dist"].get())),
                    "azimuth": float(fila["az"].get())
                })
        except ValueError:
            messagebox.showerror("Error", "Check that the values ​​for the cities are numeric.")
            return

        data['ciudades'] = ciudades_lista
        root.quit()

        btn_aceptar = ttk.Button(root, text="Ejecutar Simulación", command=aceptar)
        btn_aceptar.grid(row=1, column=0, pady=10)

        root.quit() # Detiene el mainloop

    btn_aceptar = ttk.Button(root, text="Launch Simulation", command=aceptar)
    btn_aceptar.grid(row=5, column=0, pady=10)

    root.mainloop()
    root.destroy()
    return data


