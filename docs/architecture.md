# Architecture
Use one verified upstream firmware core and hardware abstraction layer. Keep mode adapters isolated from storage and UI. RadioFoundry is the candidate baseline; verify source availability, ancestry and licenses before selecting it. Port changes individually, not by concatenating firmware binaries. CPS and firmware must share a versioned schema.
