from Fuerzas_Momento_Acero import cal_fuerzas_st
from Propiedades_Materiales import obt_prop
from Modulo_de_la_sección_comprimida import calc_bloq_equi_universal


def cal_punto_di(kd, geom_universal, cap_s, fc, fy, y_cp, es_positivo=True):
    """
    Calcula las coordenadas nominales Pn y Mn para un eje neutro dado.
    Input:
    :param kd: Profundidad del eje neutro [cm]
    :param geom_universal: Lista de dimensiones geom [bf_sup, hf_sup, bw, bf_inf, hf_inf, h]
    :param cap_s: Lista de capas de acero [[Ast_i, di]]
    :param fc: Esfuerzo de compresión del hormigón [kgf/cm^2]
    :param fy: Esfuerzo de fluencia del acero [kgf/cm^2]
    :param y_cp: Distancia de la fibra superior al Centroide Plástico [cm]
    :param es_positivo: Booleano para definir los signos de la deformación en el acero
    Output:
    :return Pn: Resistencia axial nominal [kgf]
    :return M_n: Momento nominal respecto al Centroide Plástico [kgf*cm]
    """
    Es = 2.1 * 10 ** 6  # [kgf/cm^2] - Corrección de notación científica

    # 1. Obtener propiedades y fuerzas del acero
    Ps, Ms_top = cal_fuerzas_st(kd, cap_s, Es, fy, es_positivo)
    beta_1, eps_y = obt_prop(fc, fy, Es)

    # 2. Bloque del hormigón (Llamada única y directa a la función universal)
    a = beta_1 * kd
    Ac, yc = calc_bloq_equi_universal(a, geom_universal)
    Pc = Ac * 0.85 * fc

    # 3. Equilibrio Estático
    Pn = Pc + Ps
    M_top = Ms_top + (yc * Pc)  # Momento total respecto a la fibra superior
    M_n = (y_cp * Pn) - M_top  # Traslación al Centroide Plástico (Teorema de Varignon)

    return Pn, M_n


