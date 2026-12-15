"""A resident process per store, and the thin client a CLI forwards each command to.

Starting Python and importing sldb (and a consumer such as deskops) costs most of a short
command. The resident (`server`) imports the CLI once and keeps it, with every in-process cache
sldb already validates by revision (the SQLite index rows, the composed edge index, parsed
documents), alive between commands. The client (`client`) imports nothing but the standard
library: it hands the resident its argv, cwd, environment and its own stdin/stdout/stderr file
descriptors over a Unix socket in `.sldb_cache/resident/`, and gets the exit code back. With no
resident it starts one in the background and runs the command in process; `SLDB_NO_RESIDENT=1`
always runs in process. If the store a resident serves is deleted or replaced at its path, the
resident exits instead of serving the new store from the old one's state. Nothing here is
imported by the rest of sldb.
"""
