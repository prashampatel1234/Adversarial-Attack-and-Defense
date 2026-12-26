"""The four attacks of the main matrix."""
import config
from attacks.cw_attack import CarliniWagnerAttack
from attacks.fgsm import FGSMAttack
from attacks.malgan import MalGANAttack
from attacks.pgd import PGDAttack

ATTACKS = ("FGSM", "PGD", "MalGAN", "CW")


def build_attack(name, surrogate, constraints, X_val_malware,
                 epsilon=config.EPSILON, seed=config.SEED):
    """Create one attack. MalGAN trains its generator on validation malware."""
    if name == "FGSM":
        return FGSMAttack(surrogate, constraints, epsilon)
    if name == "PGD":
        return PGDAttack(surrogate, constraints, epsilon, random_state=seed)
    if name == "MalGAN":
        return MalGANAttack(surrogate, constraints, epsilon, random_state=seed,
                            **config.MALGAN_PARAMS).fit(X_val_malware)
    if name == "CW":
        return CarliniWagnerAttack(surrogate, constraints, **config.CW_PARAMS)
    raise ValueError(f"Unknown attack: {name}")
