import numpy as np
from scipy.interpolate import RegularGridInterpolator #pip install scipy

#Modifica la resolucion del nodo creado por el domo

def generate_glow (ZEN, AZ, z0, a0, resolution = 50, background = 0.01,):

    zeniths_glow = np.linspace(0, np.pi/2, resolution) # 0 to 90 degrees
    azimuths_glow = np.linspace(0, 2*np.pi, resolution) # 0 to 360 degrees

    ZEN_glow, AZ_glow = np.meshgrid(zeniths_glow, azimuths_glow, indexing='ij')
    # Add a "bright spot" centered at zenith=0.4, azimuth=3.14
    z0 = np.pi/2
    a0 = 0

    cos_d = (
        np.cos(ZEN_glow)*np.cos(z0) + np.sin(ZEN_glow)*np.sin(z0)*np.cos(AZ_glow - a0))

    d = np.arccos(np.clip(cos_d, -1, 1))
    luminance = np.exp(-(d**2)/0.000000001) + 0.01

    interp = RegularGridInterpolator((zeniths_glow, azimuths_glow), luminance, bounds_error=False, fill_value=background)
    points = np.stack([ZEN.ravel(), AZ.ravel()], axis=-1)
    luminance = interp(points).reshape(ZEN.shape)

    return luminance

#Obtiene la posicion de las estrellas basado en las coordenadas y hora local entregadas

class RA_TO_AZI:

    def __init__(self,ra_rad, dec_rad, lat, lon, dt):
        self.ra_rad = ra_rad
        self.dec_rad = dec_rad
        self.lat = lat
        self.lon = lon
        self.dt = dt

    def radec_to_zenith_azimuth(self):
    # LST
        JD = self.dt.timestamp()/86400.0 + 2440587.5
        GST = 280.46061837 + 360.98564736629*(JD - 2451545.0)
        GST = np.deg2rad(GST % 360)
        LST = GST + self.lon

    # Hour angle
        HA = LST - self.ra_rad

    # Altitud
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