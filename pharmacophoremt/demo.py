"""A two-site native query and the path to the bundled Pharmer example."""

from importlib.resources import files

from pharmacophoremt import Pharmacophore
from pharmacophoremt.interaction_site import HBAcceptorSphere, HydrophobicSphere

pharmacophore_pharmer_file = str(
    files("pharmacophoremt").joinpath("data", "pharmer.json")
)

pharmacophore = Pharmacophore(name="Two-site example")
pharmacophore.add_interaction_site(HydrophobicSphere("[0, 0, 0] nm", "0.20 nm"))
pharmacophore.add_interaction_site(HBAcceptorSphere("[0.28, 0, 0] nm", "0.12 nm"))
