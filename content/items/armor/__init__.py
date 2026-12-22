from .improvements import (
    ArmorImprovement,
    SetArmorClassBase,
    AddArmorClassBonus,
    SetStrengthRequirement,
    SetStealthDisadvantage,
)
from engine.items.armor import AbstractArmor
from .standard import (
    PaddedArmor,
    LeatherArmor,
    StuddedLeatherArmor,
    HideArmor,
    ChainShirtArmor,
    ScaleMailArmor,
    BreastplateArmor,
    HalfPlateArmor,
    RingMailArmor,
    ChainMailArmor,
    SplintArmor,
    PlateArmor,
    ShieldArmor,
)
from .magic import (
    ArmorOfProtection,
    DragonscalePlate,
    SentinelsWatchArmor,
    StalwartsAegis,
    ReinforcedBulwark,
    WardensBuckler,
    GiantkinPlate,
    ShadowplateMail,
    VeteransChainShirt,
)

# The armor a build can wear: the Character Creator's picker offers these.
# A new one needs a line here; tests/character_creator/test_choices.py checks.
ARMOR: tuple[type[AbstractArmor], ...] = (
    ArmorOfProtection,
    DragonscalePlate,
    SentinelsWatchArmor,
    StalwartsAegis,
    ReinforcedBulwark,
    WardensBuckler,
    GiantkinPlate,
    ShadowplateMail,
    VeteransChainShirt,
    PaddedArmor,
    LeatherArmor,
    StuddedLeatherArmor,
    HideArmor,
    ChainShirtArmor,
    ScaleMailArmor,
    BreastplateArmor,
    HalfPlateArmor,
    RingMailArmor,
    ChainMailArmor,
    SplintArmor,
    PlateArmor,
    ShieldArmor,
)
