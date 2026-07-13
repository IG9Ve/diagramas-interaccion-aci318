def cal_fuerzas_st(kd, capas_acero, Es, Fy, es_positivo=True):
    """
    Calcula la fuerza y momento del acero
    Input:
    :param kd: Eje neutro medido desde cara superior [cm]
    :param capas_acero: lista de aceros [[Ast_1, d1], ..., [Ast_i, di]]
    :param Es: Módulo de rigidez Acero [kgf/cm^2]
    :param Fy: Esfuerzo de fluencia del acero [kgf/cm^2]
    Output:
    :return Ps: Sumatoria de fuerzas axiales del acero (Ps) [kgf]
    :return Ms_top: Sumatoria de momentos respecto a la fibra superior [kgf*cm]
    """
    eps_c = 0.003
    Ps = 0
    Ms_top = 0

    for Ast, d in capas_acero:
        # 1. Deformación con signo (+ compresión, - tracción)
        eps_s = eps_c * (kd - d) / kd

        # 2. Esfuerzo real limitado a la fluencia preservando el signo
        f_s = eps_s * Es
        f_s = max(-Fy, min(Fy, f_s))

        # 3. Fuerza y momento individual de la capa
        F_capa = f_s * Ast
        Ps += F_capa
        Ms_top += F_capa * d

    return Ps, Ms_top


