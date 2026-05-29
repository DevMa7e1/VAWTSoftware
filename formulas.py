rho_air = 1.225

def power_output(h: float, d: float, v: float, Cp: float):
    A = h * d
    P_wind = rho_air * (v ** 3) * A / 2
    P_out = P_wind * Cp
    return P_out