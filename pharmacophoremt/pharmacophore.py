import molsysmt as msm
import numpy as np
from argdigest import arg_digest
from smonitor import signal

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion import curation as _cached_contracts
from pharmacophoremt._private.arg_digestion.viewer_overlay import (
    CONFIG as _VIEWER_CONFIG,
)
from pharmacophoremt._private.smonitor import InvalidInteractionSiteError
from pharmacophoremt._private.smonitor.exceptions import ArgumentError

_CURATION_DIGEST = dict(
    digestion_source="pharmacophoremt._private.arg_digestion.curation",
    digestion_style="registry",
)


class Pharmacophore:
    """Native object for pharmacophores.

    A pharmacophore is a set of interaction sites defining the necessary 3D
    interaction requirements for a molecular system.

    Parameters
    ----------
    pharmacophore : :obj: (optional)
        File or object with pharmacophoric model. (Default: None)
    form : str (optional)
        Form of input pharmacophore: 'pharmer', 'ligandscout', 'rdkit', 'sdf', 'json', 'yaml'.
    name : str, optional
        Name of the pharmacophoric model.
    description : str, optional
        Short description of the model.
    molecular_system : :obj:`molsysmt.MolSys`, optional
        Molecular system linked to this pharmacophore.
    score : float, optional
        Score of the pharmacophore model.
    ref_mol : int, optional
        Index of the reference molecule.
    ref_struct : int, optional
        Index of the reference structure/frame.

    Attributes
    ----------
    name : str
        Name of the pharmacophoric model.
    description : str
        Short description of the model.
    interaction_sites : list of :obj:`pharmacophoremt.interaction_site.InteractionSite`
        List of interaction sites.
    n_interaction_sites : int
        Number of interaction sites.
    molecular_system : :obj:`molsysmt.MolSys`
        Molecular system linked to this pharmacophore.
    score : float
        Score of the pharmacophore model.
    ref_mol : int
        Index of the reference molecule.
    ref_struct : int
        Index of the reference structure/frame.
    """

    @signal(tags=["core", "pharmacophore", "init"])
    @arg_digest(type_check=True)
    def __init__(
        self,
        pharmacophore=None,
        form=None,
        name=None,
        description=None,
        molecular_system=None,
        score=None,
        ref_mol=None,
        ref_struct=None,
        skip_digestion=False,
    ):

        self.name = name
        self.description = description
        self.interaction_sites = []
        self.n_interaction_sites = 0
        self.molecular_system = molecular_system
        self.score = score
        self.ref_mol = ref_mol
        self.ref_struct = ref_struct
        self.metadata = {}

        if pharmacophore is not None:
            if form == "pharmer":
                self.__from_pharmer(pharmacophore)
            elif form == "ligandscout":
                self.__from_ligandscout(pharmacophore)
            elif form == "rdkit":
                from pharmacophoremt.io import load_rdkit

                tmp = load_rdkit(pharmacophore)
                self._copy_from(tmp)
            elif form in ["json", "yaml"]:
                from pharmacophoremt.io import load_json, load_yaml

                tmp = (
                    load_json(pharmacophore)
                    if form == "json"
                    else load_yaml(pharmacophore)
                )
                self._copy_from(tmp)
            elif form == "sdf":
                from pharmacophoremt.io import load_sdf

                tmp = load_sdf(pharmacophore)
                self._copy_from(tmp)
            else:
                raise NotImplementedError(f"Form {form} not supported in constructor.")

    def _copy_from(self, other):
        """Internal helper to copy attributes from another pharmacophore."""
        self.interaction_sites = other.interaction_sites
        self.n_interaction_sites = other.n_interaction_sites
        self.molecular_system = other.molecular_system
        self.name = other.name if other.name else self.name
        self.description = other.description if other.description else self.description
        from copy import deepcopy

        self.metadata = deepcopy(other.metadata)
        self.score = other.score
        self.ref_mol = other.ref_mol
        self.ref_struct = other.ref_struct

    def __reset(self):
        self.interaction_sites = []
        self.n_interaction_sites = 0

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True)
    def add_interaction_site(self, interaction_site, skip_digestion=False):
        """Add a new interaction site to the pharmacophore."""
        from pharmacophoremt.interaction_site.interaction_site import InteractionSite

        if not isinstance(interaction_site, InteractionSite):
            raise InvalidInteractionSiteError(
                reason="Object is not an InteractionSite instance"
            )

        self.interaction_sites.append(interaction_site)
        self.n_interaction_sites += 1

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True)
    def remove_interaction_site(self, index, skip_digestion=False):
        """Remove an interaction site by its index."""
        self.interaction_sites.pop(index)
        self.n_interaction_sites -= 1

    @signal(tags=["core", "pharmacophore", "query"])
    @arg_digest(config=_cached_contracts.CONFIG)
    def get(
        self,
        selection="all",
        feature_name=None,
        shape_name=None,
        get_center=False,
        get_radius=False,
        get_direction=False,
        get_features=False,
        skip_digestion=False,
    ):
        """Inspect selected live sites and their cached properties.

        Select all sites with ``"all"`` or pass an iterable of integer indices.
        Explicit selections preserve index order, repetitions and Python's
        negative indexing. Filter by an exact feature or shape name.

        With no output flags, return the selected live sites. A single flag
        returns its value directly. Multiple flags return a tuple in the order
        center, radius, direction and features. Centers and radii use nm and
        require the selected sites to provide the requested property. Directions
        are dimensionless arrays, with a zero vector for a site without a
        direction. Feature lists are the original site lists.

        Literal ``skip_digestion=True`` skips ArgDigest for canonical arguments.
        Selection and requested geometry checks still apply.
        """
        subset = _cached_contracts.selected_sites(self.interaction_sites, selection)

        if feature_name is not None:
            subset = [s for s in subset if feature_name in s.features]
        if shape_name is not None:
            subset = [s for s in subset if s.shape_name == shape_name]

        output = []
        if get_center:
            centers = [site.center for site in subset]
            if any(center is None for center in centers):
                raise ArgumentError(
                    argument="get_center",
                    reason="every selected site must have a center",
                )
            coordinates = (
                np.array([puw.get_value(center, to_unit="nm") for center in centers])
                if centers
                else np.empty((0, 3))
            )
            output.append(puw.quantity(coordinates, "nm"))
        if get_radius:
            radii = [site.radius for site in subset]
            if any(radius is None for radius in radii):
                raise ArgumentError(
                    argument="get_radius",
                    reason="every selected site must have a radius",
                )
            values = np.array([puw.get_value(radius, to_unit="nm") for radius in radii])
            output.append(puw.quantity(values, "nm"))
        if get_direction:
            dirs = [
                (0.0, 0.0, 0.0)
                if direction is None
                else puw.get_value(direction, to_unit="dimensionless")
                for direction in (site.direction for site in subset)
            ]
            output.append(np.array(dirs))
        if get_features:
            output.append([s.features for s in subset])

        if len(output) == 0:
            return subset
        if len(output) == 1:
            return output[0]
        return tuple(output)

    @signal(tags=["core", "pharmacophore", "view"])
    @arg_digest(config=_VIEWER_CONFIG)
    def add_to_molsysviewer(self, view, tag=None, skip_digestion=False):
        """Send cached sites as one batch to a MolSysViewer instance.

        The viewer owns tag admission and conversion of center and radius
        quantities to its display units. An empty model leaves the view alone.
        Literal ``skip_digestion=True`` skips this wrapper's ArgDigest pass for
        canonical inputs. The viewer validates the batch in both modes.
        """
        if self.n_interaction_sites == 0:
            return

        centers, radii, directions, features = self.get(
            get_center=True,
            get_radius=True,
            get_direction=True,
            get_features=True,
            skip_digestion=True,
        )

        kinds = [f[0] for f in features]

        view.shapes.add_interaction_sites(
            centers=centers,
            kinds=kinds,
            radii=radii,
            directions=directions,
            tag=tag,
            name=self.name,
        )

    @signal(tags=["core", "pharmacophore", "query"])
    @arg_digest(config=_cached_contracts.CONFIG)
    def get_distance_matrix(self, *, skip_digestion=False):
        """Return independent N x N cached center distances as a length quantity.

        Empty and singleton models return zero arrays of the corresponding size.
        Larger models require finite explicit-unit centers for every site;
        Cylinder has no inferred center. No molecular data or alignment is used.

        Parameters
        ----------
        skip_digestion : bool, default=False
            Bypass argument preprocessing for canonical inputs. Native model and
            required center checks remain active.
        """
        _cached_contracts.model(self)
        if self.n_interaction_sites < 2:
            return puw.quantity(
                np.zeros((self.n_interaction_sites, self.n_interaction_sites)), "nm"
            )
        _cached_contracts.centers(self.interaction_sites)
        centers = self.get(get_center=True, skip_digestion=True)
        coords = puw.get_value(centers, to_unit="nm")
        diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
        dist = np.sqrt(np.sum(diff**2, axis=-1))
        return puw.quantity(dist, "nm")

    @signal(tags=["core", "pharmacophore", "inspect"])
    @arg_digest(config=_cached_contracts.CONFIG)
    def to_dataframe(self, *, skip_digestion=False):
        """Inspect cached sites in a new table, including an empty fixed schema.

        Columns are index, features, shape, center and radius. Object cells retain
        the site's actual feature list and quantities; mutating those objects
        edits the model. Replacing a cell does not replace the original field.
        Missing centers/radii stay None. Use native persistence for interchange.

        Parameters
        ----------
        skip_digestion : bool, default=False
            Bypass argument preprocessing for canonical inputs. Native model
            consistency remains checked. No molecular data is accessed.
        """
        _cached_contracts.model(self)
        import pandas as pd

        data = []
        for i, site in enumerate(self.interaction_sites):
            data.append(
                {
                    "index": i,
                    "features": site.features,
                    "shape": site.shape_name,
                    "center": site.center,
                    "radius": site.radius,
                }
            )
        return pd.DataFrame(
            data, columns=["index", "features", "shape", "center", "radius"]
        )

    # ------------------------------------------------------------------
    # Refinement API
    # ------------------------------------------------------------------

    @signal(tags=["core", "pharmacophore", "copy"])
    @arg_digest(type_check=True, **_CURATION_DIGEST)
    def copy(self, name=None, skip_digestion=False):
        """Return independent sites/metadata, retaining the molecular reference.

        Parameters
        ----------
        name : str, optional
            Alternative name; None preserves the original.

        Returns
        -------
        Pharmacophore
            Public copy_pharmacophore() result; no molecular data is copied.
        """
        from pharmacophoremt.modeler.curation import copy_pharmacophore

        return copy_pharmacophore(self, name=name)

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True, **_CURATION_DIGEST)
    def set_radius(self, index, radius, skip_digestion=False):
        """Set the radius of one interaction site.

        Parameters
        ----------
        index : int, sequence of int or 'all'
            Local sites to modify. Every target must have an actual radius.
        radius : quantity
            New radius as a puw quantity (e.g. ``puw.quantity(0.2, 'nm')``).
        """
        from pharmacophoremt.modeler.curation import edit_pharmacophore

        edit_pharmacophore(self, site_indices=index, radius=radius, in_place=True)

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True, **_CURATION_DIGEST)
    def set_essential(self, index, essential, skip_digestion=False):
        """Toggle the essential flag of one or all interaction sites.

        Parameters
        ----------
        index : int, sequence of int or 'all'
            Index of the site, or ``'all'`` to set all sites at once.
        essential : bool
            New essential value.
        """
        from pharmacophoremt.modeler.curation import edit_pharmacophore

        edit_pharmacophore(self, site_indices=index, essential=essential, in_place=True)

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True, **_CURATION_DIGEST)
    def set_weight(self, index, weight, skip_digestion=False):
        """Set finite nonnegative weights through public edit_pharmacophore().

        Parameters
        ----------
        index : int, sequence of int or 'all'
            Local target sites. Zero weight retains essential/exclusion semantics.
        weight : float
            Explicit independent weight, not automatically inferred from activity.
        """
        from pharmacophoremt.modeler.curation import edit_pharmacophore

        edit_pharmacophore(self, site_indices=index, weight=weight, in_place=True)

    @signal(tags=["core", "pharmacophore", "edit"])
    @arg_digest(type_check=True, **_CURATION_DIGEST)
    def set_sigma(self, index, sigma, skip_digestion=False):
        """Edit Gaussian widths separately from radii, preserving source history.

        Parameters
        ----------
        index : int, sequence of int or 'all'
            Local GaussianKernel sites; incompatible targets raise before mutation.
        sigma : positive length quantity
            Explicit Gaussian width.
        """
        from pharmacophoremt.modeler.curation import edit_pharmacophore

        edit_pharmacophore(self, site_indices=index, sigma=sigma, in_place=True)

    @signal(tags=["core", "pharmacophore", "merge"])
    @arg_digest(config=_cached_contracts.CONFIG)
    def merge(self, other, *, skip_digestion=False):
        """Compose independent constraints from self followed by other.

        Delegate to compose_pharmacophores with duplicate_policy='keep' and
        component labels 'self'/'other'. Repeated sites remain independent
        occurrences. The result keeps self's name, description and live molecular
        reference; no molecular inspection, copying or alignment occurs.

        Both inputs' metadata, scores and references remain in
        metadata['components']; the output score and ref_mol are None. A common
        known ref_struct is retained, while conflicting declared frames raise.
        Matching frame indices do not authenticate a common molecular origin.
        The caller must supply hypotheses in the same coordinate frame.

        Unlike the old shared-site concatenation, output sites and metadata are
        independent. Component provenance replaces the former promise of
        copying self's metadata directly into the result's root dictionary.

        Parameters
        ----------
        other : Pharmacophore
            Second hypothesis in the caller-declared common frame.
        skip_digestion : bool, default=False
            Skip this call's argument preprocessing for canonical inputs.
            Composition retains its own admission and scientific checks.

        Returns
        -------
        Pharmacophore
            Independent joint hypothesis with complete component provenance.
        """
        from pharmacophoremt.modeler.composition import compose_pharmacophores

        merged = compose_pharmacophores(
            {"self": self, "other": other},
            duplicate_policy="keep",
            name=self.name,
        )
        merged.description = self.description
        return merged

    @signal(tags=["core", "pharmacophore", "compare"])
    @arg_digest(config=_cached_contracts.CONFIG)
    def similarity(
        self, other, tolerance_nm=0.15, *, method="ordered_greedy", skip_digestion=False
    ):
        """Compute an explicitly selected center/feature similarity score.

        For each site in self, the best-matching site in other (same feature,
        minimum distance) is found. A pair is counted as matched when the
        centroid distance ≤ ``tolerance_nm``. The result is the Dice coefficient:

            similarity = 2 * |matched_pairs| / (N_self + N_other)

        Parameters
        ----------
        other : Pharmacophore
        tolerance_nm : float
            Finite nonnegative numeric distance in nm (default 0.15 nm = 1.5 Å).
            This fixed-unit scalar does not follow application standard units.
        method : {'ordered_greedy', 'maximum_cardinality'}, default='ordered_greedy'
            Preserve the legacy score, or explicitly request symmetric positive
            Point/Sphere center overlap. The symmetric route uses the public
            compare_pharmacophores() tool's default quotas. Use that tool for
            correspondence, criteria, attribution and expert budget control.
        skip_digestion : bool, default=False
            Bypass argument preprocessing for canonical inputs. Native model,
            numeric threshold and present-center validation remain active.

        Returns
        -------
        float
            Score in [0, 1]; two empty models score zero. In ordered_greedy, missing centers
            remain unmatched and count in the denominator. Feature lists match
            on any shared name; each counterpart is used at most once.

        Notes
        -----
        Greedy assignment depends on site order and can change when the models
        are swapped. This is not maximum-matching symmetric Dice similarity.
        Coordinates must already share a caller-declared frame; no alignment,
        orientation, radius, weight, essential or exclusion logic is applied.
        These legacy limitations apply to method='ordered_greedy'.
        """
        method = _cached_contracts.comparison_method(method)
        if method == "maximum_cardinality":
            from pharmacophoremt.comparison import compare_pharmacophores

            tolerance = _cached_contracts.tolerance_nm(tolerance_nm)
            return compare_pharmacophores(
                self, other, distance_tolerance=puw.quantity(tolerance, "nm")
            )["similarity"]
        _cached_contracts.model(self)
        _cached_contracts.model(other)
        tolerance_nm = _cached_contracts.tolerance_nm(tolerance_nm)
        _cached_contracts.centers(self.interaction_sites, allow_missing=True)
        _cached_contracts.centers(other.interaction_sites, allow_missing=True)
        matched = 0
        used_other = set()

        for site in self.interaction_sites:
            if site.center is None:
                continue
            c_self = puw.get_value(site.center, to_unit="nm")
            best_dist = float("inf")
            best_j = None
            for j, o_site in enumerate(other.interaction_sites):
                if j in used_other:
                    continue
                if o_site.center is None:
                    continue
                if not set(site.features) & set(o_site.features):
                    continue
                dist = float(
                    np.linalg.norm(c_self - puw.get_value(o_site.center, to_unit="nm"))
                )
                if dist < best_dist:
                    best_dist = dist
                    best_j = j
            if best_j is not None and best_dist <= tolerance_nm:
                matched += 1
                used_other.add(best_j)

        n_self = self.n_interaction_sites
        n_other = other.n_interaction_sites
        if n_self + n_other == 0:
            return 0.0
        return 2.0 * matched / (n_self + n_other)

    def __repr__(self):
        name = getattr(self, "name", "unnamed")
        n_sites = getattr(self, "n_interaction_sites", 0)
        return f"<Pharmacophore '{name}' with {n_sites} interaction sites>"

    def __from_pharmer(self, pharmacophore):
        from pharmacophoremt.io import from_pharmer as _from_pharmer

        tmp = _from_pharmer(pharmacophore)
        self._copy_from(tmp)

    def __from_ligandscout(self, pharmacophore):
        from pharmacophoremt.io import from_ligandscout as _from_ligandscout

        tmp = _from_ligandscout(pharmacophore)
        self._copy_from(tmp)

    @signal(tags=["core", "pharmacophore", "view"])
    @arg_digest(type_check=True)
    def add_to_NGLView(
        self, view, color_palette="pharmacophoremt", skip_digestion=False
    ):
        for interaction_site in self.interaction_sites:
            interaction_site.add_to_NGLView(view, color_palette=color_palette)

    @signal(tags=["core", "pharmacophore", "view"])
    @arg_digest(type_check=True)
    def show(self, color_palette="pharmacophoremt", skip_digestion=False):
        if self.molecular_system is not None:
            view = msm.view(self.molecular_system, standardize=False)
            self.add_to_NGLView(view, color_palette=color_palette)
        else:
            from pharmacophoremt._private.viewer import new_view

            view = new_view()
            self.add_to_molsysviewer(view, skip_digestion=True)
        return view
