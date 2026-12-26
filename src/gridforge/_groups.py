"""Grid-local terminal groups and bundle entity references."""

from ._categories import categories
from ._outfit import component, fields


class References:
    """The bundle lists grid roots first, then aliases to child object IDs."""

    def __init__(self, children, count):
        self.children = children
        self.count = count
        self.aliases = {}

    def __call__(self, key):
        oid = self.children[key]["$ObjectId"]
        return self.aliases.setdefault(oid, self.count + len(self.aliases))


def group_path(value):
    parts = [value] if isinstance(value, str) else value
    if (
        not isinstance(parts, list)
        or not parts
        or any(
            not isinstance(p, str)
            or not p
            or p.strip() != p
            or not p.isprintable()
            or len(p) > 128
            for p in parts
        )
    ):
        raise ValueError("Expected group name or nonempty array of group names")
    return tuple(parts)


def build_groups(rows, grids, refs, automatic=()):
    """Emit the tree and index the effective members of every path."""
    if not isinstance(rows, list):
        raise ValueError("Expected groups array")
    result = {}
    names = set()
    assigned = set()

    def build(root, row, parent):
        fields(row, ("name",), ("blocks", "subgroups", "show_in_terminal"))
        path = parent + group_path([row["name"]])
        identity = (root, tuple(p.casefold() for p in path))
        if identity in names:
            raise ValueError(f"Duplicate group on {root}: {path}")
        names.add(identity)
        indices = row.get("blocks", [])
        sub = row.get("subgroups", [])
        visible = row.get("show_in_terminal", True)
        if (
            not isinstance(indices, list)
            or not isinstance(sub, list)
            or type(visible) != bool
        ):
            raise ValueError(
                "Expected block and subgroup arrays and boolean show_in_terminal"
            )
        direct = []
        members = {}
        for index in indices:
            key = (root, index)
            if type(index) != int or key not in refs.children or key in assigned:
                raise ValueError(f"Missing or duplicate member of {path}")
            component(refs.children[key], "FunctionalBlock", "PowerableBlock")
            assigned.add(key)
            members[index] = None
            direct.append(refs(key))
        children = []
        for child in sub:
            node, nested = build(root, child, path)
            children.append(node)
            members.update(nested)
        if not members:
            raise ValueError(f"Empty group {path}")
        result[root, path] = tuple(members)
        return {
            "Blocks": direct,
            "SubGroups": children,
            "DisplayName": path[-1],
            "ShowInTerminal": visible,
            "Depth": len(path),
        }, members

    def add(row):
        fields(row, ("root", "name"), ("blocks", "subgroups", "show_in_terminal"))
        root = row["root"]
        if not isinstance(root, str) or root not in grids:
            raise ValueError("Unknown group root")
        builder = component(grids[root], "CubeGridGroupsComponent")
        if builder.get("Groups") is None:
            builder["Groups"] = []
        node, _ = build(root, {k: v for k, v in row.items() if k != "root"}, ())
        builder["Groups"].append(node)

    for row in rows:
        add(row)
    for plan in automatic:
        for label, indices in categories(plan, assigned).items():
            while (plan.name, (label.casefold(),)) in names:
                label = "Other " + label
            add({"root": plan.name, "name": label, "blocks": indices})
    return result
