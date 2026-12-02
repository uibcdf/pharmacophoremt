import xml.etree.ElementTree as ET

from argdigest import arg_digest

from pharmacophoremt import interaction_site as interaction_sites
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.pharmer_io import CONFIG

from ._projection import _options, _sphere_export, _write_export

# Mapping from LigandScout feature types to pharmacophoremt feature names
LS_TO_PHMT = {
    "HBD": "hb donor",
    "HBA": "hb acceptor",
    "PI": "positive charge",
    "NI": "negative charge",
    "H": "hydrophobicity",
    "AR": "aromatic ring",
    "EXCL": "excluded volume",
}

# Mapping from pharmacophoremt feature names to LigandScout feature types
PHMT_TO_LS = {v: k for k, v in LS_TO_PHMT.items()}


def from_ligandscout(pharmacophore):
    """Import a pharmacophore from a LigandScout .pml file.

    Parameters
    ----------
    pharmacophore : str
        Path to the .pml file.

    Returns
    -------
    Pharmacophore
        The imported pharmacophore object.
    """
    from pharmacophoremt.pharmacophore import Pharmacophore

    tmp_ph = Pharmacophore()

    tree = ET.parse(pharmacophore)
    root = tree.getroot()

    # LigandScout PML usually has a <pharmacophore> root or similar
    # We iterate over features. Note: LS structure can vary slightly by version.
    for feature_xml in root.findall(".//feature"):
        ls_type = feature_xml.get("type")
        if ls_type not in LS_TO_PHMT:
            continue

        phmt_feature = LS_TO_PHMT[ls_type]

        # Position and Tolerance
        pos_xml = feature_xml.find("position")
        if pos_xml is None:
            continue

        center = puw.quantity(
            [float(pos_xml.get("x")), float(pos_xml.get("y")), float(pos_xml.get("z"))],
            "angstroms",
        )

        radius = puw.quantity(float(pos_xml.get("tolerance", 1.0)), "angstroms")

        # Check for directionality (Vectorial features)
        dir_xml = feature_xml.find("direction")

        if dir_xml is not None and phmt_feature in [
            "hb donor",
            "hb acceptor",
            "aromatic ring",
        ]:
            direction = [
                float(dir_xml.get("x")),
                float(dir_xml.get("y")),
                float(dir_xml.get("z")),
            ]

            if phmt_feature == "hb donor":
                site = interaction_sites.HBDonorSphereAndVector(
                    center, radius, direction
                )
            elif phmt_feature == "hb acceptor":
                site = interaction_sites.HBAcceptorSphereAndVector(
                    center, radius, direction
                )
            elif phmt_feature == "aromatic ring":
                site = interaction_sites.AromaticRingSphereAndVector(
                    center, radius, direction
                )
        else:
            # Non-vectorial or fallback to Sphere
            if phmt_feature == "hydrophobicity":
                site = interaction_sites.HydrophobicSphere(center, radius)
            elif phmt_feature == "positive charge":
                site = interaction_sites.PositiveChargeSphere(center, radius)
            elif phmt_feature == "negative charge":
                site = interaction_sites.NegativeChargeSphere(center, radius)
            elif phmt_feature == "excluded volume":
                site = interaction_sites.ExcludedVolumeSphere(center, radius)
            elif phmt_feature == "aromatic ring":
                site = interaction_sites.AromaticRingSphere(center, radius)
            elif phmt_feature == "hb donor":
                site = interaction_sites.HBDonorSphere(center, radius)
            elif phmt_feature == "hb acceptor":
                site = interaction_sites.HBAcceptorSphere(center, radius)
            else:
                # Default generic site if no specialized class matches
                from pharmacophoremt.interaction_site.shape.sphere import Sphere

                site = interaction_sites.InteractionSite(
                    Sphere(center, radius), phmt_feature
                )

        tmp_ph.add_interaction_site(site)

    return tmp_ph


@arg_digest(config=CONFIG)
def to_ligandscout(
    pharmacophore,
    file_name=None,
    *,
    on_loss="raise",
    return_report=False,
    skip_digestion=False,
):
    """Write the supported LigandScout PML spherical profile in angstroms.

    By default a loss of feature alternatives, essential status or weight
    raises ProjectionLossError. Opt into those projections with on_loss="warn"
    or "ignore". Unsupported families and shapes always raise. Return the
    field report on request.
    """
    _options(return_report, on_loss)
    rows, report = _sphere_export(
        pharmacophore, "ligandscout_export", PHMT_TO_LS, {"HBD", "HBA", "AR"}, on_loss
    )
    root = ET.Element(
        "pharmacophore", name=pharmacophore.name or "PharmacophoreMT Export"
    )
    for i, (type_name, (x, y, z), radius, direction) in enumerate(rows):
        feature = ET.SubElement(root, "feature", type=type_name, id=str(i))
        ET.SubElement(
            feature, "position", x=repr(x), y=repr(y), z=repr(z), tolerance=repr(radius)
        )
        if direction is not None:
            ET.SubElement(
                feature,
                "direction",
                {
                    axis: repr(value)
                    for axis, value in zip("xyz", direction, strict=True)
                },
            )
    if file_name:
        _write_export(
            file_name, ET.tostring(root, encoding="UTF-8", xml_declaration=True)
        )
    return report if return_report else None
