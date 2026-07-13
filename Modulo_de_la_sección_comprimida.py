def calc_bloq_equi_universal(a, geom_universal):
    """
    Calcula el bloque equivalente de compresión para CUALQUIER sección (Rectángulo, T, I, Cajón).
    La compresión SIEMPRE ataca desde arriba (y=0). Para momento negativo, simplemente
    se le debe dar la vuelta a la geometría al ingresar los datos.

    Input:
    :param a: Profundidad del bloque de compresión [cm]
    :param geom_universal: [bf_sup, hf_sup, bw, bf_inf, hf_inf, h]
        bf_sup: Ancho del ala superior [cm]
        hf_sup: Espesor del ala superior [cm]
        bw: Ancho del alma (Para cajón: suma de las dos paredes) [cm]
        bf_inf: Ancho del ala inferior [cm]
        hf_inf: Espesor del ala inferior [cm]
        h: Altura total de la sección [cm]
    """
    bf_sup, hf_sup, bw, bf_inf, hf_inf, h = geom_universal

    # Límite físico: El bloque no puede ser mayor a la altura total
    a = min(a, h)

    # CASO 1: Bloque contenido totalmente en el ala superior
    if a <= hf_sup:
        Ac = bf_sup * a
        yc = a / 2.0

    # CASO 2: Bloque atraviesa el ala superior y corta el alma
    elif hf_sup < a <= (h - hf_inf):
        area_ala = bf_sup * hf_sup
        momento_ala = area_ala * (hf_sup / 2.0)

        h_alma_comprimida = a - hf_sup
        area_alma = bw * h_alma_comprimida
        momento_alma = area_alma * (hf_sup + h_alma_comprimida / 2.0)

        Ac = area_ala + area_alma
        yc = (momento_ala + momento_alma) / Ac

    # CASO 3: Bloque llega hasta el ala inferior
    else:
        area_ala_sup = bf_sup * hf_sup
        momento_ala_sup = area_ala_sup * (hf_sup / 2.0)

        h_alma_total = h - hf_sup - hf_inf
        area_alma = bw * h_alma_total
        momento_alma = area_alma * (hf_sup + h_alma_total / 2.0)

        h_ala_inf_comprimida = a - hf_sup - h_alma_total
        area_ala_inf = bf_inf * h_ala_inf_comprimida
        momento_ala_inf = area_ala_inf * (hf_sup + h_alma_total + h_ala_inf_comprimida / 2.0)

        Ac = area_ala_sup + area_alma + area_ala_inf
        yc = (momento_ala_sup + momento_alma + momento_ala_inf) / Ac

    return Ac, yc