import runpy
for step in ("generate_data", "etl_report"):
    runpy.run_path(f"src/{step}.py", run_name="__main__")
