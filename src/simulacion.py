"""Cálculo del presupuesto ilustrativo."""


def presupuesto_estimado(presupuesto, pronostico, actual):
    """Aplica la variación prevista de la canasta, con consumo constante."""
    if presupuesto < 0 or pronostico <= 0 or actual <= 0:
        raise ValueError("Los montos no son válidos.")
    return presupuesto * pronostico / actual
