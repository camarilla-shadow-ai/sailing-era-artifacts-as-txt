"""Verify the Sailing Era ship catalog using only the published artifact text."""
from collections import Counter, defaultdict
from pathlib import Path
import re

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").is_file())
CATALOGS = {
    31: "artifacts.e.shipbuilding/artifact.00031.shared.catalog.fs-yard-profile.txt",
    302: "artifacts.e.ships/artifact.00302.shared.catalog.ship-register.txt",
    304: "artifacts.d.items-fs-parts/artifact.00304.shared.catalog.fs-parts.txt",
    338: "artifacts.e.shipbuilding/artifact.00338.server.shipyard.install-skill.txt",
    339: "artifacts.e.ship-grading/artifact.00339.server.shipyard.dismantle-grade.txt",
    447: "artifacts.e.ship-skills/artifact.00447.server.ship.activate-skill.txt",
}
STARTERS = {"45": "Trade", "47": "Battle", "48": "Adventure"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _include_label(path, root):
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def catalog_lines(path, active=None, done=None, root=None):
    # active is the recursion stack. done is paths already finished.
    # A path still on active is a cycle. A finished path is an alias and is not walked twice.
    if active is None:
        active = []
    if done is None:
        done = set()
    if root is None:
        root = ROOT
    resolved = path.resolve()
    if resolved in active:
        chain = [_include_label(item, root) for item in active]
        chain.append(_include_label(resolved, root))
        raise ValueError("Include cycle: " + " -> ".join(chain))
    if resolved in done:
        return
    active.append(resolved)
    try:
        for row in path.read_text().splitlines():
            for prefix in ("data Resource index artifacts.", "data Resource artifacts."):
                if row.startswith(prefix):
                    filename = row[row.index("artifacts."):].split(" = ", 1)[0]
                    yield from catalog_lines(root / filename, active, done, root)
                    break
            else:
                yield row
    finally:
        active.pop()
        done.add(resolved)


def section(owner, title):
    parent = ROOT / CATALOGS[owner]
    inline = False
    for line in catalog_lines(parent):
        if line.startswith("data Begin = "):
            inline = line[13:].split("  |  ")[0].startswith(title)
            continue
        if line.startswith("data End = "):
            inline = False
            continue
        if inline:
            tag, value = line[5:].split(" = ", 1)
            yield tag, value.split("  |  ")
            continue
        if not line.startswith("data Part artifacts."):  # "data Part = n | Records" headers of included source tables
            continue
        filename, subject = line[10:].split(" = ", 1)
        if subject.split("  |  ")[0].startswith(title):
            with (ROOT / filename).open() as source:
                for _ in range(3):
                    next(source)
                for row in source:
                    tag, value = row.rstrip("\n")[5:].split(" = ", 1)
                    yield tag, value.split("  |  ")


def named(value):
    match = re.fullmatch(r"(.+) \[(\d+)\]", value)
    require(match, f"Invalid named ID in {value}")
    return match.group(1), match.group(2)


def field(parts, prefix):
    matches = [v[len(prefix)+1:] for v in parts if v.startswith(prefix + " ")]
    require(len(matches) == 1, f"Expected one {prefix} field in {parts}")
    return matches[0]


def number(parts, prefix):
    return int(field(parts, prefix).replace(",", ""))


def quantities(value):
    return {name: int(q) for q, name in (s.split(" x ", 1) for s in value.split(", "))}


def verify_catalog():
    cities, menu, port_names, ships, ship_ports, eligibility = {}, {}, {}, {}, {}, {}
    for tag, cells in section(31, "City directory"):
        if tag == "City":
            name, city = named(cells[0])
            require(city not in cities, f"Duplicate city {city}")
            cities[city] = (number(cells, "Ships"), number(cells, "Builds"), field(cells, "Site"))
            port_names[city] = name
        if tag == "Ships offered":
            menu[city] = set(cells[0].split(", "))
    for tag, cells in section(302, "Playable ship profiles"):
        if tag == "Ship":
            name, ship = named(cells[0])
            require(ship not in ships, f"Duplicate ship {ship}")
            ships[ship] = name, field(cells, "Purpose"), int(field(cells, "Size band"))
        elif tag == "Build ports":
            ship_ports[ship] = set(cells[0].split(", "))
        elif tag == "Performance":
            require(number(cells, "Durability") > 0, f"Invalid hull durability {ship}")
        elif tag == "Capacity":
            require(0 < number(cells, "Minimum crew") <= number(cells, "Maximum crew"), f"Invalid crew {ship}")
    for tag, cells in section(302, "Ship eligibility by native ID"):
        if tag == "Eligibility":
            name, ship = named(cells[0])
            require(ship not in eligibility, f"Duplicate eligibility {ship}")
            eligibility[ship] = field(cells, "Status")
            if eligibility[ship] == "playable":
                require(ships.get(ship, (None,))[0] == name, f"Unmatched playable ship {ship}")
    require(len(cities) == 230 and len(eligibility) == 1205, "Incomplete source population")
    require(set(ships) == {k for k, status in eligibility.items() if status == "playable"}, "Eligibility disagrees")
    parts = {}
    for tag, cells in section(304, "Shipyard suppliers and component effects"):
        if tag == "Component":
            name = cells[0]
            require(name not in parts and number(cells, "Ducats each") > 0, f"Invalid supplier {name}")
            parts[name] = set(field(cells, "Sizes").split(", "))
    # reward or drop only parts: no supplier offer, the player brings them to a build or recipe
    brought = {}
    for tag, cells in section(304, "Component effects without supplier offer"):
        if tag == "Component":
            require(cells[0] not in parts and cells[0] not in brought and "No supplier offer" in cells[2], f"Invalid reward-only part {cells[0]}")
            brought[cells[0]] = set(field(cells, "Sizes").split(", "))
    usable = {**parts, **brought}
    require(not set(parts).intersection({"Empty Hull", "Double-Acting Cylinder", "Separate Condenser", "Planetary Gear Mechanism"}), "Invalid supplier")
    keys, offers, destinations, unlocked = set(), defaultdict(set), defaultdict(set), defaultdict(set)
    city_builds = Counter()
    fixtures = {}
    for tag, cells in section(31, "Shipyard orders"):
        if tag == "Yard":
            port, city = named(cells[0])
            require(port_names.get(city) == port, f"Unknown yard {city}")
        elif tag == "Build":
            name, ship = named(cells[0])
            hull = field(cells, "Hull")
            key = (city, ship, hull)
            require(ship in ships and ships[ship][0] == name and key not in keys, f"Invalid offer {key}")
            band = ("small", "small", "medium", "large", "large")[ships[ship][2]-1]
            require(band in usable.get(hull, set()), f"Incompatible build hull {key}")
            keys.add(key)
            offers[city].add(name)
            destinations[ship].add(port)
            city_builds[city] += 1
        elif tag == "Parts":
            for slot in ("Main sail", "Gunport", "Included panel"):
                require(band in usable.get(field(cells, slot), set()), f"Unavailable {slot} for {key}")
            require(field(cells, "Optional armaments") == "0-2", f"Missing armament slots {key}")
        elif tag == "Commission":
            rank = number(cells, "Shipbuilding rank")
            require(1 <= rank <= 20 and number(cells, "Ducats") > 0 and number(cells, "Sea days") > 0, f"Invalid terms {key}")
        elif tag == "Unlock":
            personal, shared = number(cells, "Personal investment ducats"), number(cells, "City development points")
            yard_rank, nation = number(cells, "Yard rank"), field(cells, "Builder nation")
            require(personal >= 0 and 0 <= shared <= 100000 and yard_rank in (1, 2), f"Unreachable terms {key}")
            fixtures[port, name, hull] = (personal, shared)
            if ship in STARTERS and rank == yard_rank == 1 and personal == shared == 0 and nation == "any":
                require(ships[ship][1] == STARTERS[ship], f"Wrong starter role {name}")
                unlocked[city].add(ship)
    for city, (count, build_count, kind) in cities.items():
        require(count == len(offers[city]) and build_count == city_builds[city], f"Incorrect yard totals for {port_names[city]}")
        require(menu.get(city, set()) == offers[city], f"Incorrect yard menu for {port_names[city]}")
        if kind in {"harbour", "company colony"}:
            require(unlocked[city] == set(STARTERS), f"Incomplete opening yard {port_names[city]}")
    for ship in ships:
        require(destinations[ship] and ship_ports[ship] == destinations[ship], f"Incorrect ports for {ships[ship][0]}")
    for key, gates in {
        ("Lisbon", "Caravel", "General Small Hull"): (120000, 20000),
        ("Calicut", "Cruise Light Clipper", "Medium Flush Deck Style Hull"): (300000, 20000),
        ("Muscat", "Xebec", "General Large Hull"): (600000, 40000),
        ("London", "St. Lawrence", "Large 3-decked Hull"): (2000000, 70000),
        ("Boston", "St. Lawrence", "Large 3-decked Hull"): (2000000, 70000),
    }.items():
        require(fixtures.get(key) == gates, f"Incorrect unlock {key}")
    skill_ids, recipe_ships, recipes = set(), set(), 0
    for tag, cells in section(447, "Ship skill effects"):
        if tag == "Skill":
            _, skill = named(cells[0])
            require(skill not in skill_ids, f"Duplicate skill {skill}")
            skill_ids.add(skill)
        elif tag == "Dedicated fitting" and field(cells, "Allowed") == "yes":
            require(number(cells, "Permits") > 0 and number(cells, "Shipbuilding rank") > 0, f"Invalid dedicated fit {skill}")
            # Steam Engine stays in the evidence catalog and is withheld from live supply.
            if skill == "2132":
                continue
            require(all(p in parts and q > 0 for p, q in quantities(field(cells, "Parts")).items()), f"Missing dedicated part {skill}")
    for tag, cells in section(338, "Optional skill installations by ship"):
        if tag == "Skill fittings for":
            _, ship = named(cells[0])
        elif tag == "Install":
            _, skill = named(cells[0])
            require(ship in ships and skill in skill_ids, f"Unknown recipe {ship} / {skill}")
            require(all(p in parts and q > 0 for p, q in quantities(field(cells, "Parts")).items()), f"Unavailable recipe {ship} / {skill}")
            recipe_ships.add(ship)
            recipes += 1
    require(recipe_ships == set(ships), "Missing ship skill recipes")
    returns = {(number(c, "Grade"), field(c, "Size")) for t, c in section(339, "Dismantling returns") if t == "Blueprint return"}
    require(returns == {(g, size) for g in range(1, 9) for size in ("small", "medium", "large")}, "Dismantling coverage")
    require((len(unlocked), len(ships), len(keys), len(parts), recipes) == (210, 263, 1503, 185, 1307) and len(brought) == 12, "Incomplete gameplay catalog")
    print(f"Verified {len(cities)} city records, {len(unlocked)} shipyards, {len(ships)} ships, {len(keys)} builds, {len(parts)} supplies, {len(brought)} reward-only parts and {recipes} skill recipes.")


def CatalogTraversal_should_report_cycle_when_include_returns_to_active_ancestor():
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "artifacts.a.txt").write_text("data Resource artifacts.b.txt = child\n", encoding="utf-8")
        (root / "artifacts.b.txt").write_text("data Resource artifacts.a.txt = parent\n", encoding="utf-8")
        try:
            list(catalog_lines(root / "artifacts.a.txt", root=root))
        except ValueError as error:
            message = str(error)
        else:
            raise AssertionError("include cycle was skipped")
        require("Include cycle:" in message and "artifacts.a.txt" in message and "artifacts.b.txt" in message, message)
        (root / "artifacts.p.txt").write_text(
            "data Resource artifacts.s.txt = one\ndata Resource artifacts.s.txt = two\n",
            encoding="utf-8",
        )
        (root / "artifacts.s.txt").write_text("data Row = shared\n", encoding="utf-8")
        rows = list(catalog_lines(root / "artifacts.p.txt", root=root))
        require(rows.count("data Row = shared") == 1, rows)


if __name__ == "__main__":
    verify_catalog()
