# Digital directory: accepted UI requirement
Separate operational menus for Contacts (individual/private destinations), DMR TG, P25 TG, NXDN TG, D-STAR REF, YSF Rooms and M17 Destinations. Also expose RX Group Lists and Search All; caller-ID lookup database is separate from programmable destinations.

Use protocol and destination-kind discriminators in the logical directory. Numeric IDs are scoped by protocol, kind and where appropriate system/network; do not deduplicate across protocols or assume all destinations use numeric IDs. D-STAR callsign/reflector/module and M17 callsign/reflector are distinct typed addresses. YSF room selection depends on supported network/hotspot mechanisms and is not assumed to be native RF talkgroup selection.

Use stable record IDs and shared storage allocation rather than fixed per-menu quotas. Preserve legacy DMR slots and references during migration; current FFC1 snapshot is unchanged and contains legacy DMR records only. Unknown or unsupported record types must not be silently converted. Keep RX lists typed and separate from the caller-ID database.

On a channel, the destination picker defaults to that channel's compatible protocol and system. Never silently change channel mode or enable transmission when choosing a destination. Offer search, add, edit and delete for supported programmable records, with reference checks. Hide or disable unsupported actions and modes. CPS mirrors directory categories and validates protocol-specific imports. Menu implementation and actual storage schema remain pending.

Acceptance tests: identical numeric IDs in DMR and P25 remain separate; private and group destinations remain distinct; search is scoped to the chosen menu; legacy slot references remain intact; incompatible destinations cannot be assigned to channels; D-STAR module and callsign round-trip without numeric coercion; no fixed 1024 per-category cap.
