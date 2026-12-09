# ui.py
import duckdb

# The viewer stores its notebooks in this scratch file (writable).
con = duckdb.connect("ui_catalog.duckdb")

# Your real data is attached read-only, so the viewer can't change it.
con.sql("attach 'ttc.duckdb' as ttc (read_only)")
con.sql("use ttc")

con.sql("CALL start_ui()")
input("Viewer running. Press Enter to stop...")