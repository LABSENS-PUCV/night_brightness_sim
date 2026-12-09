import numpy as np
from matplotlib import cm
from matplotlib.colors import Normalize, LogNorm


class SkyPlotter:
    def __init__(self, use_log=False, vmin=None, vmax=None):
        self._norm = None  # Will be shared between dome and projection
        self._use_log = use_log
        self._vmin = vmin
        self._vmax = vmax

    def _ensure_norm(self, luminance, image=None):
        if self._norm is None:
            if image is not None:
                vmin = min(np.nanmin(luminance), np.nanmin(image))
                vmax = max(np.nanmax(luminance), np.nanmax(image))
            else:
                vmin = np.nanmin(luminance)
                vmax = np.nanmax(luminance)

            if self._vmin is not None:
                vmin = self._vmin
            if self._vmax is not None:
                vmax = self._vmax

            if self._use_log:
                luminance = np.clip(luminance, 1e-10, None)  # Avoid log(0)
                self._norm = LogNorm(vmin=max(vmin, 1e-10), vmax=max(vmax, 1e-10))
            else:
                self._norm = Normalize(vmin=vmin, vmax=vmax)

    def plot_dome(self, ax, zeniths, azimuths, luminance, fov_1=None, fov_2 =None, image=None):
        ZEN, AZ = np.meshgrid(zeniths, azimuths, indexing='ij')  # <<< az first!

        R = 1  # unit sphere
        X = R * np.sin(ZEN) * np.cos(AZ)
        Y = R * np.sin(ZEN) * np.sin(AZ)
        Z = R * np.cos(ZEN)

        self._ensure_norm(luminance, image)
        colors = cm.cividis(self._norm(luminance))

        ax.view_init(elev=30, azim=0)
        ax.plot_surface(X, Y, Z, facecolors=colors, rstride=1, cstride=1,
                        antialiased=False, shade=False, alpha=1)
        ax.set_xlim([-1, 1])
        ax.set_ylim([-1, 1])
        ax.set_zlim([0, 1])
        ax.set_box_aspect([1, 1, 0.5])

        if fov_1:
            x_circ_1, y_circ_1, z_circ_1 = fov_1.get_cartesian_circle(n_points=200)
            ax.plot(
                x_circ_1, y_circ_1, z_circ_1,
                color='g', linewidth=1.5, zorder=10
            )
        if fov_2:
                x_circ_2, y_circ_2, z_circ_2 = fov_2.get_cartesian_circle(n_points=200)
                ax.plot(
                    x_circ_2, y_circ_2, z_circ_2,
                    color='w', linewidth=1.5, zorder=10
                )

    def plot_star_dome(self, ax, zeniths, azimuths, luminance, fov=None, fov_2=None, image=None):
        ZEN, AZ = np.meshgrid(zeniths, azimuths, indexing='ij')

        R = 1
        X = R * np.sin(ZEN) * np.cos(AZ)
        Y = R * np.sin(ZEN) * np.sin(AZ)
        Z = R * np.cos(ZEN)

        Xf = X.flatten()
        Yf = Y.flatten()
        Zf = Z.flatten()
        Lf = luminance.flatten()

        mask = np.isfinite(Lf) & (Lf > 1e-12)
        Xf, Yf, Zf, Lf = Xf[mask], Yf[mask], Zf[mask], Lf[mask]

        self._norm = None
        self._ensure_norm(Lf)
        print("Lf stats:", np.min(Lf), np.max(Lf), np.isnan(Lf).sum(), np.isinf(Lf).sum())
        sc = ax.scatter(Xf, Yf, Zf, c=Lf, cmap='cividis', norm=self._norm,
                        s=10, marker='o', alpha=0.05, linewidth=0)
        

        ax.view_init(elev=30, azim=0)
        ax.set_xlim([-1, 1])
        ax.set_ylim([-1, 1])
        ax.set_zlim([0, 1])
        ax.set_box_aspect([1, 1, 0.5])
        if fov:
            x_circ_1, y_circ_1, z_circ_1 = fov.get_cartesian_circle(n_points=200)
            ax.plot(x_circ_1, y_circ_1, z_circ_1, color='g', linewidth=1.5, zorder=10)
        if fov_2:
                x_circ_2, y_circ_2, z_circ_2 = fov_2.get_cartesian_circle(n_points=200)
                ax.plot(x_circ_2, y_circ_2, z_circ_2, color='w', linewidth=1.5, zorder=10)

#     Optional
        # fig = ax.get_figure()
        # fig.colorbar(sc, ax=ax, shrink=0.5)

    def plot_projection(self, ax, image, title="Projection", extent=[-1, 1, -1, 1]):
        if self._norm is None:
            self._norm = Normalize(vmin=np.min(image), vmax=np.max(image))
        rotated = np.rot90(image, k=1)  # 90° counterclockwise
        ax.imshow(rotated, origin='lower', extent=extent, cmap='inferno', norm=self._norm)
        ax.set_title(title)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.invert_xaxis()


class FOV:
    def __init__(self, theta_max, theta_dir=0, phi_dir=0):
        self.theta_max = theta_max      # apertura del FOV
        self.theta_dir = theta_dir      # hacia dónde apunta (zenit)
        self.phi_dir = phi_dir          # hacia dónde apunta (azimut)

    def get_cartesian_circle(self, n_points=200):
        #Genera las coordenadas 3D del borde circular para graficar
        phi = np.linspace(0, 2*np.pi, n_points)
        theta = self.theta_max
        #Construye el anillo del FOV, centrado
        x = np.sin(theta) * np.cos(phi)
        y = np.sin(theta) * np.sin(phi)
        z = np.full_like(phi, np.cos(theta))
        #Matriz de rotacion de y (inclina el cono desde el cenit)
        Ry = np.array([
            [ np.cos(self.theta_dir), 0, np.sin(self.theta_dir)],
            [ 0,                      1, 0                     ],
            [-np.sin(self.theta_dir), 0, np.cos(self.theta_dir)]
        ])
        #Matriz de rotación de z (inclina el cono en azimut)
        Rz = np.array([
            [np.cos(self.phi_dir), -np.sin(self.phi_dir), 0],
            [np.sin(self.phi_dir),  np.cos(self.phi_dir), 0],
            [0,                     0,                    1]
        ])
        #Combina las rotacions
        R = Rz @ Ry 
        pts = np.vstack((x, y, z))
        rotated = R @ pts

        return rotated[0], rotated[1], rotated[2]
    
    def get_direction_vector(self):
        #Devuelve el vector unitario del centro del FOV
        return np.array([
        np.sin(self.theta_dir) * np.cos(self.phi_dir),
        np.sin(self.theta_dir) * np.sin(self.phi_dir),
        np.cos(self.theta_dir)
        ])
    
