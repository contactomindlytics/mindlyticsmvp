"""
Servicio de reglas de productividad SIN IA.

Incluye:
- Ranking de documentos: recencia + mismo proyecto + due pronto + nº comentarios.
- Índice de carga diaria: horas en reunión + back-to-back + fragmentación (<30').
- Slots convenientes: días/huecos con menos carga, evitar tercer back-to-back, respetar foco.

Todas las funciones operan con estructuras de dicts sencillas para facilitar el uso
desde routers/servicios sin acoplarse a modelos específicos.
"""

from __future__ import annotations

from datetime import datetime, timedelta, time, timezone
from math import log1p
from typing import Any, Dict, List, Optional, Tuple


def _parse_dt(value: Any) -> Optional[datetime]:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            # ISO 8601
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except Exception:
            return None
    return None


def rank_documents(
    docs: List[Dict[str, Any]],
    *,
    project_id: Optional[int] = None,
    now: Optional[datetime] = None,
) -> List[Dict[str, Any]]:
    """
    Rankear documentos por score compuesto:
    - Recencia (máx 30 días, decaimiento lineal)
    - Mismo proyecto (+0.20)
    - Due pronto (<= 3 días, decaimiento lineal hasta 0) (+0.30 máx)
    - Nº comentarios (log1p(count) * 0.10)

    Espera keys opcionales por doc: created_at, modified_at, due_date, project_id, comments_count.
    Devuelve los docs con campo adicional "_score" y ordenados desc.
    """
    now = now or datetime.now(timezone.utc)

    ranked: List[Tuple[float, Dict[str, Any]]] = []
    for d in docs:
        created = _parse_dt(d.get("modified_at")) or _parse_dt(d.get("created_at")) or now
        due = _parse_dt(d.get("due_date"))
        same_project = 1.0 if project_id is not None and d.get("project_id") == project_id else 0.0
        comments = float(d.get("comments_count") or 0)

        # Recencia: 0..1 (<=30 días)
        days = max(0.0, (now - created).days)
        recency = max(0.0, 1.0 - min(days / 30.0, 1.0))

        # Due pronto: si existe due_date y está dentro de 3 días
        due_score = 0.0
        if due and due >= now:
            delta_days = (due - now).days + ((due - now).seconds / 86400.0)
            if delta_days <= 3.0:
                due_score = max(0.0, 1.0 - (delta_days / 3.0)) * 0.30

        score = (recency * 0.50) + (same_project * 0.20) + due_score + (log1p(comments) * 0.10)
        ranked.append((score, d))

    ranked.sort(key=lambda x: x[0], reverse=True)
    result: List[Dict[str, Any]] = []
    for sc, d in ranked:
        dd = dict(d)
        dd["_score"] = round(sc, 4)
        result.append(dd)
    return result


def daily_load_index(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calcular índice de carga diaria a partir de eventos (reuniones):
    - Horas en reunión: suma de duración
    - Back-to-back: número de adyacencias sin gap
    - Fragmentación: número de gaps libres < 30 minutos

    Evento esperado: {"start": "HH:MM", "end": "HH:MM"} en hora local.
    Devuelve índice 0..100 y breakdown.
    """
    def parse_t(hhmm: str) -> time:
        h, m = hhmm.split(":")
        return time(int(h), int(m))

    # Normalizar y ordenar
    slots: List[Tuple[time, time]] = []
    for e in events:
        try:
            s = parse_t(str(e.get("start")))
            e_ = parse_t(str(e.get("end")))
            if s < e_:
                slots.append((s, e_))
        except Exception:
            continue
    slots.sort(key=lambda x: x[0])

    # Métricas
    total_minutes = 0
    b2b = 0
    tiny_gaps = 0

    def to_minutes(t: time) -> int:
        return t.hour * 60 + t.minute

    prev_end: Optional[time] = None
    for s, e_ in slots:
        dur = to_minutes(e_) - to_minutes(s)
        total_minutes += max(0, dur)
        if prev_end is not None:
            gap = to_minutes(s) - to_minutes(prev_end)
            if gap == 0:
                b2b += 1
            elif 0 < gap < 30:
                tiny_gaps += 1
        prev_end = e_

    # Índice: ponderación simple
    hours = total_minutes / 60.0
    index = min(100.0, (hours * 10.0) + (b2b * 10.0) + (tiny_gaps * 5.0))
    return {
        "index": round(index, 2),
        "hours_in_meetings": round(hours, 2),
        "back_to_back": b2b,
        "fragmentation_slots": tiny_gaps,
    }


def convenient_slots(
    days_events: Dict[str, List[Dict[str, Any]]],
    *,
    focus_blocks: Optional[List[Dict[str, str]]] = None,
    min_slot_minutes: int = 30,
    max_days: int = 7,
) -> List[Dict[str, Any]]:
    """
    Sugerir slots convenientes:
    - Buscar huecos >= min_slot_minutes
    - Evitar programar un tercer back-to-back
    - Respetar bloques de foco (no sugerir dentro)

    Parámetros:
    - days_events: {"YYYY-MM-DD": [{"start": "HH:MM", "end": "HH:MM"}, ...]}
    - focus_blocks: lista de {"date": "YYYY-MM-DD", "start": "HH:MM", "end": "HH:MM"}
    """
    def parse_t(hhmm: str) -> time:
        h, m = hhmm.split(":")
        return time(int(h), int(m))

    def to_minutes(t: time) -> int:
        return t.hour * 60 + t.minute

    focus_index: Dict[str, List[Tuple[time, time]]] = {}
    for fb in focus_blocks or []:
        try:
            dt = str(fb.get("date"))
            s = parse_t(str(fb.get("start")))
            e_ = parse_t(str(fb.get("end")))
            if s < e_:
                focus_index.setdefault(dt, []).append((s, e_))
        except Exception:
            continue

    suggestions: List[Dict[str, Any]] = []
    for day, events in list(days_events.items())[:max_days]:
        slots: List[Tuple[time, time]] = []
        for e in events:
            try:
                s = parse_t(str(e.get("start")))
                e_ = parse_t(str(e.get("end")))
                if s < e_:
                    slots.append((s, e_))
            except Exception:
                continue
        slots.sort(key=lambda x: x[0])

        # Calcular huecos libres
        day_start = time(9, 0)
        day_end = time(18, 0)
        prev = day_start
        b2b_streak = 0
        for s, e_ in slots + [(day_end, day_end)]:
            # Evitar tercer back-to-back
            if prev == s:
                b2b_streak += 1
            else:
                b2b_streak = 0

            gap = to_minutes(s) - to_minutes(prev)
            if gap >= min_slot_minutes and b2b_streak < 2:
                # Respetar foco
                is_in_focus = False
                for fs, fe in focus_index.get(day, []):
                    if not (parse_t("%02d:%02d" % (to_minutes(prev)//60, to_minutes(prev)%60)) >= fe or s <= fs):
                        # solape
                        is_in_focus = True
                        break
                if not is_in_focus:
                    suggestions.append({
                        "date": day,
                        "start": "%02d:%02d" % (to_minutes(prev)//60, to_minutes(prev)%60),
                        "end": "%02d:%02d" % (to_minutes(prev + (time(0, gap)))//60, to_minutes(prev + (time(0, gap)))%60) if False else "%02d:%02d" % (to_minutes(prev)//60 + (gap // 60), (to_minutes(prev) % 60 + gap % 60) % 60),
                        "duration_min": gap,
                    })
            prev = e_

    # Ordenar por duración desc
    suggestions.sort(key=lambda x: x["duration_min"], reverse=True)
    return suggestions