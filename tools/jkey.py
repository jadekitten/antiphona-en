"""Translation-memory key: a hash of the original line, so the repo never stores the Japanese script.
tl/tm*.json map jkey(japanese) -> english.  Japanese text itself comes from the game (script_jp.json, not committed)."""
import hashlib
def jkey(jp): return '#'+hashlib.sha1(jp.encode('utf-8')).hexdigest()[:16]
