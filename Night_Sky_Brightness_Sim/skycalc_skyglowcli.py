import os
import numpy as np
import astropy.units as u
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, AltAz, get_body
from skycalc_cli.skycalc import SkyModel, AlmanacQuery, SkyCalcError
import tempfile
import time

def get_sky_glow(ra, dec, fecha_utc, lam_min=500.0, lam_max=600.0, pwv=2.5, incl_moon="N", lat=None, lon=None):
    fecha_str = str(fecha_utc).strip().replace(" ", "T").split(".")[0].split("+")[0]
    ra_deg = float(ra) % 360.0
    dec_deg = float(dec)

    # 1. Consulta base del almanaque (fase lunar, coordenadas eclípticas, estación)
    almanaque = AlmanacQuery({
        "ra": ra_deg,
        "dec": dec_deg,
        "date": fecha_str
    })
    Almanaq = almanaque.query()
    #Configuración del cielo 
    sky_parameters = {
        "airmass": 1.5,
        "pwv_mode": "pwv",
        "time": 0,
        "pwv": pwv,
        "incl_moon": incl_moon,
        "wmin": max(300.0, float(lam_min) - 5.0),
        "wmax": float(lam_max) + 5.0,
        "wgrid_mode": "fixed_wavelength_step",
        "wdelta": 0.1
    }
    sky_parameters.update(Almanaq)
    sky_parameters["msolflux"] = 130.0

    # 2. Si se entregan lat y lon locales, recalcula geometría para tu ubicación real
    if lat is not None and lon is not None:
        Location = EarthLocation(lat=float(lat) * u.deg, lon=float(lon) * u.deg)
        time = Time(fecha_str, format="isot", scale="utc")
        marco_local = AltAz(obstime=time, location=Location)

        objetivo_altaz = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg).transform_to(marco_local)
        luna_altaz = get_body("moon", time, Location).transform_to(marco_local)

        z_local = np.clip(90.0 - objetivo_altaz.alt.deg, 0.0, 70.5)
        sky_parameters["airmass"] = float(1.0 / np.cos(np.radians(z_local)))
        sky_parameters["moon_alt"] = float(luna_altaz.alt.deg)
        sky_parameters["moon_target_sep"] = float(objetivo_altaz.separation(luna_altaz).deg)

    # 3. Asegura airmass válido [1.0, 3.0] y coherencia geométrica |z - z_moon| <= rho <= |z + z_moon|
    airmass = float(np.clip(sky_parameters.get("airmass", 1.5), 1.0, 3.0))
    sky_parameters["airmass"] = airmass

    z_deg = np.degrees(np.arccos(1.0 / airmass))
    z_moon = 90.0 - float(sky_parameters.get("moon_alt", -90.0))
    rho_min = abs(z_deg - z_moon)
    rho_max = min(180.0, abs(z_deg + z_moon))
    if rho_max - rho_min > 0.02:
        rho_min += 0.01
        rho_max -= 0.01

    actual_rho = float(sky_parameters.get("moon_target_sep", rho_min))
    sky_parameters["moon_target_sep"] = float(np.clip(actual_rho, rho_min, rho_max))

    # 4. Llamada a SkyCalc y lectura del espectro
    sky_model = SkyModel()
    sky_model.callwith(sky_parameters)

    tmp = tempfile.NamedTemporaryFile(suffix=".fits", delete=False)
    archivo_temp = tmp.name
    tmp.close()  # Cierra el handle antes de que SkyModel escriba en él

    sky_model.write(archivo_temp)

    try:
        with fits.open(archivo_temp, memmap=False) as hdul:
            data = hdul[1].data
            lam = np.array(data["lam"], copy=True)
            flux_um = np.array(data["flux"], copy=True)
    finally:
        if os.path.exists(archivo_temp):
            os.remove(archivo_temp)

    return lam, flux_um

_last_skycalc = None

def skyglow(ra, dec, fecha_utc, lam_min=500.0, lam_max=600.0, pwv=2.5, incl_moon="N", F0_V_energy=3.60994e-09, lat=None, lon=None):
    global _last_skycalc
    #En caso de fallar la conexión con Skycalc, utiliza el dato anterior
    for intento in range(3):  # Hasta 3 intentos antes de usar respaldo
        try:
            lam, flux_um = get_sky_glow(
                ra=ra, dec=dec, fecha_utc=fecha_utc,
                lam_min=lam_min, lam_max=lam_max,
                pwv=pwv, incl_moon=incl_moon, lat=lat, lon=lon
            )
            flux_nm = flux_um / 1000.0
            mask = (lam >= lam_min) & (lam <= lam_max)
            lam_eff = np.mean(lam[mask])
            sky_flux = np.trapezoid(flux_nm[mask], lam[mask])

            h, c = 6.62607015e-34, 2.99792458e8
            Ph = h * c / (lam_eff * 1e-9)
            N0_density = (F0_V_energy / 100.0) / Ph
            n0_total = N0_density * (lam_max - lam_min)

            _last_skycalc = (n0_total, sky_flux)
            return n0_total, sky_flux

        except (SkyCalcError, Exception) as e:
            print(f"[Aviso SkyCalc] Fallo de conexión (intento {intento + 1}/3): {e}")
            time.sleep(0.5)

    # Si fallaron los 3 intentos pero ya tenemos un valor previo de la simulación, lo reutilizamos
    if _last_skycalc is not None:
        print("[Aviso SkyCalc] Usando último valor válido de cielo natural para no detener el ciclo.")
        return _last_skycalc

    raise RuntimeError("No se pudo conectar con el servidor de SkyCalc en el arranque de la simulación.")