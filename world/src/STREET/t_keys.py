import kinds, lots, collections
c = collections.Counter(); s = collections.defaultdict(set)
for id, l in lots.L.items():
    if l["kind"] == "playground": continue
    h = kinds.make(l)
    for n, m in (("B", h.B), ("W", h.W), ("R", h.R), ("G", h.G)):
        q = m.q if hasattr(m, "q") else None
        for k in (getattr(m, "keys", None) or (m.__dict__.get("parts") or {})): s[n].add(k if isinstance(k, str) else str(k)[:40])
    if id == "N1": print({k: type(v).__name__ for k, v in m.__dict__.items()}); print("inst", h.inst[:5], "text", h.text[:2], "boxes", h.boxes[:2], "plants", h.plants[:2], "wet", h.wet[:2], "spots", h.spots[:2], "room", h.roomlist[:2])
print(dict(s))
