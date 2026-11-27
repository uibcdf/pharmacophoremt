"""Optional MolSysViewer construction guarded before importing the provider."""

from depdigest import dep_digest


@dep_digest("molsysviewer")
def new_view(molecular_system=None):
    if molecular_system is not None:
        from molsysmt import view

        return view(molecular_system, viewer="MolSysViewer")

    from molsysviewer import MolSysView

    return MolSysView()
