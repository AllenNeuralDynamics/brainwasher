# Changelog

# mixology-v1.0.2
* Adds mkdocs documentation site with auto-generated API docs, deployed to GitHub Pages on merge to `main`

# brainwasher-v0.3.1, brainslosher-v0.3.1, seqflow-v0.3.2
* Adds per-instrument mkdocs documentation, built and deployed to GitHub Pages with the root docs

# mixology-v1.0.1
* Fixes ruff format and lint errors across `src/mixology`
* Removes the unused legacy `protocol` module
* Adds GitHub Actions workflows for lint/test on pull requests and per-package releases (tags are named `<package>-v<version>`)
* Instruments now pin mixology to the `mixology-v1.0.0` tag

# brainwasher, brainslosher, seqflow
* Fixes ruff format and lint errors
* Seqflow: renames `seqflow_client_test.py` to `seqflow_client.py` so pytest does not collect it, and adds a placeholder test

# brainslosher-v0.3.1
* Improves the brainslosher README with clearer setup, startup, client/server usage, development workflow, and safety notes.
* Adds pre-run validation check for waste container overflow and prohibits run if check fails

# v1.0.0
* Refactors structure to have instruments as uv workspaces
* Renames project to mixology

# v0.3.0
* Drains chamber in thread in initialization function to unblock interaction during draining


# v0.1.0
* Tease out common functionality from brainwasher class into a base `Instrument` class.
* Create Brainslosher class deriving from base `Instrument` class
* Create dependency groups in *pyproject.toml* to simplify installation process for distinct instruments: `brainwasher_group` and `brainslosher_group`
* Create launch script for the Brainslosher in *scripts* folder.

# v0.0.0
* Stable point of core Brainwasher functionality. Features include:
  * Instantiate instrument from `device-spinner` yaml file
  * Run in simulation mode option by using a different yaml file with specific instruments mocked as simulated versions.
  * Ensure thread-safety with a `@lock_flowpath` decorator that makes specific functions that use shared hardware thread safe.
  * Take instructions from a "job" file, a yaml encoding a list of steps.
    * Include a pydantic model for the job file.
  * Implement *pause*, *resume*, *abort* functionality.
  * Track pause state in job file.
    * Functionality is abstracted up so that calling `run` on a job file auto-resumes if the job was previously paused.
  * Track execution history in the job file.
