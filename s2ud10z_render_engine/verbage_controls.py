from __future__ import annotations

DEFAULT_BROOKLYNESE_MAP = {
    "yo run it": {"domain": "transport", "action": "play_timeline", "params": {"speed": 1.0}},
    "hold up": {"domain": "transport", "action": "pause_timeline", "params": {}},
    "run that back": {"domain": "transport", "action": "seek_relative", "params": {"seconds": -5}},
    "push in tight": {"domain": "smartspective", "action": "camera_cut", "params": {"rig": "tight_closeup", "fov": 35}},
    "pull back wide": {"domain": "smartspective", "action": "camera_cut", "params": {"rig": "block_wide", "fov": 75}},
    "spin the block": {"domain": "smartspective", "action": "camera_orbit", "params": {"degrees": 360, "speed": 0.6}},
    "light up the ave": {"domain": "atmosphere", "action": "set_lighting", "params": {"preset": "90s_sodium_orange"}},
    "heavy static": {"domain": "sp3ck", "action": "mutate_particles", "params": {"density": 1.8, "turbulence": 0.9}},
    "square up": {"domain": "game", "action": "enter_combat_stance", "params": {"input_buffer_frames": 4}},
    "deadass lock in": {"domain": "game", "action": "lock_target", "params": {"assist": True}},
}

VALID_MEDIA_TYPES = {"movie", "show", "game"}


def resolve_verbage(phrase: str, custom_lexicon: dict | None = None) -> dict:
    lexicon = {**DEFAULT_BROOKLYNESE_MAP, **(custom_lexicon or {})}
    normalized = " ".join(phrase.strip().lower().split())
    if normalized in lexicon:
        return {"phrase": normalized, "matched": True, **lexicon[normalized]}
    return {
        "phrase": normalized,
        "matched": False,
        "domain": "fallback",
        "action": "noop_log",
        "params": {"raw": phrase},
    }


def validate_studio_job(job: dict) -> dict:
    media_type = str(job.get("media_type", "show")).lower()
    if media_type not in VALID_MEDIA_TYPES:
        raise ValueError(f"Unsupported media_type '{media_type}'. Expected one of {sorted(VALID_MEDIA_TYPES)}.")

    custom_lexicon = job.get("verbage", {}).get("lexicon", {})
    cues = job.get("verbage", {}).get("cues", [])
    resolved_cues = [
        {"at_sec": cue.get("at_sec", 0.0), **resolve_verbage(cue.get("phrase", ""), custom_lexicon)}
        for cue in cues
    ]

    return {
        "media_type": media_type,
        "lexicon_size": len({**DEFAULT_BROOKLYNESE_MAP, **custom_lexicon}),
        "resolved_cues": resolved_cues,
    }
