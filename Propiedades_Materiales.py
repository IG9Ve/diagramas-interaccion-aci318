def obt_prop(f_c, f_y, E_s):
    """
    Calcula propiedades mecánicas y factores normativos.
    Input
    :param f_c: Esfuerzo de compresión del hormigón [kgf/cm^2]
    :param f_y: Esfuerzo de fluencia del acero [kgf/cm^2]
    :param E_s: Módulo de elasticidad del acero [kgf/cm^2]
    Output
    :return beta_1: Factor de profundidad del bloque equivalente de Whitney [-]
    :return eps_y: Deformación unitaria de fluencia del acero [strain]
    """
    # Conversión interna de f_c a MPa para usar la fórmula directa del ACI
    f_c_mpa = f_c / 10.0

    if f_c_mpa <= 28:
        beta_1 = 0.85
    else:
        # Calcula el factor y asegura que no sea menor al límite normativo de 0.65
        beta_1_calc = 0.85 - (0.05 * (f_c_mpa - 28) / 7)
        beta_1 = max(0.65, beta_1_calc)

    eps_y = f_y / E_s

    return beta_1, eps_y