"""Private, explicitly bookmarked venues in the existing profile store."""

import hashlib
import json
from urllib.parse import urlencode

from .locales import city_keys
from .taste import TasteError, TasteStore, text


def my_places(taste, args, session):
    try:
        owner, path = taste.binding(session)
        store = TasteStore(path)
        action = args["action"]
        if action == "places_list":
            city = city_keys(args.get("country_code"), args.get("city")) if "city" in args else ()
            items = store.places(owner, city)
            tag = args.get("tag", "")
            if tag and not text(tag, 50):
                raise TasteError("invalid_tag")
            return json.dumps(
                {
                    "places": [
                        p
                        for p in items
                        if ("country_code" not in args or p["country_code"] == args["country_code"])
                        and ("collection" not in args or p["collection"] == args["collection"])
                        and (
                            not tag
                            or any(tag.lstrip("#").casefold() in t.casefold() for t in p["tags"])
                        )
                    ]
                },
                ensure_ascii=False,
            )
        if action == "places_remove" and text(args.get("id"), 16):
            store.change_place(owner, args["id"])
            taste.invalidate(owner, path)
            result = {"removed": args["id"]}
        elif action == "places_save" and "id" in args:
            if not text(args["id"], 16) or args.get("collection") not in ("try", "favorite"):
                raise TasteError("invalid_place")
            result = {"saved": store.change_place(owner, args["id"], move_to=args["collection"])}
        elif action == "places_save":
            city = city_keys(args.get("country_code"), args.get("city"))[0]
            name, address, tags = args.get("name"), args.get("address"), args.get("tags")
            if (
                not text(name, 150)
                or not text(address, 200)
                or args.get("collection") not in ("favorite", "try")
                or not isinstance(tags, list)
                or not 1 <= len(tags) <= 6
                or not all(text(t, 50) and t.lstrip("#") for t in tags)
            ):
                raise TasteError("invalid_place")
            identity = [city, name.casefold(), address.casefold()]
            key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:16]
            query = ", ".join((name, address, args["city"], args["country_code"]))
            item = {
                "id": key,
                "name": name,
                "address": address,
                "city": args["city"],
                "country_code": args["country_code"],
                "collection": args["collection"],
                "tags": list(dict.fromkeys(t.lstrip("#").casefold() for t in tags)),
                "maps": "https://www.google.com/maps/search/?"
                + urlencode({"api": 1, "query": query}),
            }
            store.change_place(owner, key, city, item)
            result = {"saved": item}
        else:
            raise TasteError("invalid_arguments")
        return json.dumps(result, ensure_ascii=False)
    except TasteError as error:
        return json.dumps({"error": str(error)})


def nearby(taste, session, country, city, meal, location):
    try:
        owner, path = taste.binding(session)
        items = TasteStore(path).places(owner, city_keys(country, city))
    except TasteError:
        return []
    intent = f"{meal} {location}".casefold()
    items.sort(key=lambda p: sum(tag in intent for tag in p["tags"]), reverse=True)
    return [{k: p[k] for k in ("name", "address", "collection", "tags")} for p in items[:5]]
