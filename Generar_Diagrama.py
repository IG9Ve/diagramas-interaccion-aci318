from Momento_Fuerza_nominal import cal_punto_di
import numpy as np
import matplotlib.pyplot as plt


def gen_diagrama_completo(num_puntos, geom, cap_s, fc, fy, y_cp):
    """
    Genera, grafica y guarda el diagrama de interacción completo (nominal y de diseño).

    Input:
    :param num_puntos: Número total de puntos a iterar para la resolución de la curva [-]
    :param geom: Lista de dimensiones universales [bf_sup, hf_sup, bw, bf_inf, hf_inf, h] en [cm]
    :param cap_s: Lista de capas de acero [[Ast_i, di]] con áreas en [cm^2] y distancias en [cm]
    :param fc: Esfuerzo de compresión del hormigón [kgf/cm^2]
    :param fy: Esfuerzo de fluencia del acero [kgf/cm^2]
    :param y_cp: Distancia de la fibra superior al Centroide Plástico [cm]

    Output:
    :return Pn_total: Lista unificada de Carga Axial Nominal [tonf]
    :return Mn_total: Lista unificada de Momento Nominal [tonf*m]
    :return Pu_total: Lista unificada de Carga Axial de Diseño [tonf]
    :return Mu_total: Lista unificada de Momento de Diseño [tonf*m]
    """
    # Desempaquetamos los 6 parámetros de la matriz universal
    bf_sup, hf_sup, bw, bf_inf, hf_inf, h = geom

    # Cálculo del Área Bruta (Ag) universal (Ala Sup + Ala Inf + Alma)
    Ag = (bf_sup * hf_sup) + (bf_inf * hf_inf) + (bw * (h - hf_sup - hf_inf))

    Es = 2.1 * 10 ** 6
    eps_ty = fy / Es
    d_t = max([capa[1] for capa in cap_s])

    # Función auxiliar para calcular PHI (para no repetir código)
    def get_phi(kd, d_t, eps_ty):
        eps_t = 0.003 * (d_t - kd) / kd
        if eps_t <= eps_ty: return 0.65
        if eps_t >= 0.005: return 0.90
        return 0.65 + 0.25 * (eps_t - eps_ty) / (0.005 - eps_ty)

    # Listas para Positivo y Negativo
    Pn_pos, Mn_pos, Pu_pos, Mu_pos = [], [], [], []
    Pn_neg, Mn_neg, Pu_neg, Mu_neg = [], [], [], []

    # 1. BARRIDO LADO POSITIVO
    kd_array = np.concatenate(
        (np.linspace(10000, h, int(num_puntos * 0.2)), np.linspace(h, 0.1, int(num_puntos * 0.8))))
    Ast_total = sum([c[0] for c in cap_s])
    Pn_max = 0.80 * (0.85 * fc * (Ag - Ast_total) + fy * Ast_total)

    for kd in kd_array:
        # Se pasa la matriz geom tal cual para el lado positivo
        Pn, Mn = cal_punto_di(kd, geom, cap_s, fc, fy, y_cp, es_positivo=True)
        phi = get_phi(kd, d_t, eps_ty)
        Pn_pos.append(min(Pn, Pn_max) / 1000.0)
        Mn_pos.append(Mn / 100000.0)
        Pu_pos.append(min(Pn * phi, 0.65 * Pn_max) / 1000.0)
        Mu_pos.append((Mn * phi) / 100000.0)

    # 2. BARRIDO LADO NEGATIVO
    cap_s_neg = [[Ast, h - d] for Ast, d in cap_s]
    y_cp_neg = h - y_cp
    d_t_neg = max([capa[1] for capa in cap_s_neg])

    # INVERSIÓN GEOMÉTRICA: El ala inferior pasa a ser la superior y viceversa
    geom_neg = [bf_inf, hf_inf, bw, bf_sup, hf_sup, h]

    for kd in kd_array:
        # Se pasa geom_neg para que la función universal lo analice invertido
        Pn, Mn = cal_punto_di(kd, geom_neg, cap_s_neg, fc, fy, y_cp_neg, es_positivo=False)
        phi = get_phi(kd, d_t_neg, eps_ty)
        Pn_neg.append(min(Pn, Pn_max) / 1000.0)
        Mn_neg.append(-Mn / 100000.0)  # Momento negativo
        Pu_neg.append(min(Pn * phi, 0.65 * Pn_max) / 1000.0)
        Mu_neg.append(-(Mn * phi) / 100000.0)

    # 3. UNIÓN DE LISTAS (Invertimos los negativos para que la curva sea continua)
    Pn_total = Pn_neg[::-1] + Pn_pos
    Mn_total = Mn_neg[::-1] + Mn_pos
    Pu_total = Pu_neg[::-1] + Pu_pos
    Mu_total = Mu_neg[::-1] + Mu_pos

    # 4. PLOTEO
    plt.figure(figsize=(10, 7))
    plt.plot(Mn_total, Pn_total, '-', color='#1f77b4', linewidth=2, label='DI nominal')
    plt.plot(Mu_total, Pu_total, '-', color='#ff7f0e', linewidth=2, label='DI diseño')
    plt.axhline(0, color='black', linewidth=1)
    plt.axvline(0, color='black', linewidth=1)
    plt.grid(True, linestyle='-', color='whitesmoke')

    # CALCULAMOS MÁRGENES DINÁMICOS
    m_min, m_max = min(Mn_total), max(Mn_total)
    p_min, p_max = min(Pn_total), max(Pn_total)

    margin_m = (m_max - m_min) * 0.1
    margin_p = (p_max - p_min) * 0.1

    plt.xlim(m_min - margin_m, m_max + margin_m)
    plt.ylim(p_min - margin_p, p_max + margin_p)
    plt.xlabel('M [tonf*m]')
    plt.ylabel('P [tonf]')
    plt.legend()

    # 5. Guardar la figura y retornar datos
    plt.savefig('Diagrama_Interaccion_Completo.png', dpi=300, bbox_inches='tight')
    plt.show()

    print("Diagrama guardado exitosamente.")
    print(f"Longitud lista negativa: {len(Mn_neg)}")
    print(f"Longitud lista positiva: {len(Mn_pos)}")
    print(f"Momento mínimo: {min(Mn_total):.2f}")
    print(f"Momento máximo: {max(Mn_total):.2f}")

    return Pn_total, Mn_total, Pu_total, Mu_total