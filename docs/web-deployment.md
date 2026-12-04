# Website deployment
The live hamradio.vk2fox.com.au site could not be retrieved. Baseline is the RadioWorks v1.3.0 release used in the previous VK2FOX deployment; exact local customisations are not verified.
Run:
```
git submodule update --init --recursive upstream/radioworks-web
python -m pip install -r upstream/radioworks-web/site/requirements.txt
python tools/build_web.py --zip build/VK2FOX-Frankenfirmware-Web.zip
```
The output build/web/frankenfirmware is intended to be copied into the existing website root as frankenfirmware/. Preserve existing radioworks/ and other website assets. Serve from HTTPS or localhost. The bundle is relocatable if upstream assets resolve relative paths; verify in a browser before publishing. A 25 MiB per-file Cloudflare check is included. For existing Wrangler deployments, merge the generated directory into the existing site output before running the existing deployment command. Do not deploy this directory alone over the whole site.
GitHub Actions builds a downloadable archive; no automatic production deployment. No credentials needed. Legacy engine is upstream RadioWorks only, with no Frankenfirmware expanded-format write support. Directory editor exports staging CSV, not a flashable codeplug. No release binaries included. The upstream flasher may offer its own upstream build/install functionality; explicitly labelled legacy. Retain all original notices.
