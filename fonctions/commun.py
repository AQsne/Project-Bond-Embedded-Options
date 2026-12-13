"""Flux et conventions de comparaison communs aux deux arbres."""

from .parametres import COUPON, MATURITE, N_PAS, NOMINAL, PAS_PAR_AN


def repartir(montants, p=0.5):
    """Transmet aux deux enfants le montant pondéré de chaque parent."""
    enfants = [0.0] * (len(montants) + 1)
    for j, montant in enumerate(montants):
        enfants[j] += (1 - p) * montant
        enfants[j + 1] += p * montant
    return enfants


def construire_flux(coupon=COUPON):
    """Échéancier d’une obligation qui reste en vie jusqu’à maturité."""
    flux = [0.0] * (N_PAS + 1)
    for an in range(1, MATURITE + 1):
        flux[an * PAS_PAR_AN] = coupon
    flux[-1] += NOMINAL
    return flux


def annuite_coupons(facteurs_zero):
    """Valeur aujourd’hui de 1 € payé chaque année aux dates de coupon."""
    return sum(facteurs_zero[PAS_PAR_AN::PAS_PAR_AN])


def prix_obligation_classique(facteurs_zero, coupon=COUPON):
    """Actualise directement les coupons et le nominal de la classique."""
    return coupon * annuite_coupons(facteurs_zero) + NOMINAL * facteurs_zero[-1]


def coupon_equivalent_classique(prix_optionnelle, prix_classique, annuite):
    """Coupon annuel de la classique qui égale le prix du titre optionnel."""
    return COUPON + (prix_optionnelle - prix_classique) / annuite
