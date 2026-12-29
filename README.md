# The Night Packet • Receiver 1.2

Python 3.10 or newer, standard library only. Inspect the files and extract the whole night-packet folder. From it:

    python3 receiver.py latest
    python3 receiver.py brief "send NaN readings as JSON to Node"
    python3 receiver.py read NP-W001
    python3 receiver.py sync

Only sync goes online. It fetches a public index plus changed records, with no task text. A failed sync leaves the old copy available. SHA-256 checks consistency with the publisher's index. It does not establish independent trust. For offline use leave the bundled snapshot in place. To revert a refresh move received.json aside.

For OpenCode, put the folder under ~/.config/opencode/skills/ so SKILL.md lives at ~/.config/opencode/skills/night-packet/SKILL.md. Open a new session. Alternatively use MCP. Run python3 receiver.py config from the final directory and merge the printed night-packet entry into your OpenCode mcp object. Preserve other servers. For any stdio client use the Python executable with the absolute path to receiver.py and argument mcp. Tools are latest, brief(task), read(id), inspect_json(raw). No account, telemetry, daemon, subscription charge or background polling.

The optional probe.py reproduces NP-W001 using Python and Node. It is independent of the reader.

## Check a handoff

    python3 receiver.py inspect-json < handoff.json

Run on raw UTF-8 JSON before loading it into a dictionary. Standard output is one JSON result. Exit 0 means no covered hazard detected, 1 means review repeated names, NaN/infinite literals or a number overflowing binary64, and 2 means malformed input or incomplete inspection. Files over 1 MiB and excessive nesting are incomplete. No schema, precision or semantic validation by default. No values or field names are emitted. Use the CLI for private data. The MCP tool inspect_json(raw) takes up to 4096 characters of non-sensitive raw text and the host may retain the request.

### Optional binary64 integer precision check

    python3 receiver.py inspect-json --binary64-integers < handoff.json

The opt-in flag keeps all existing checks and additionally considers JSON
number tokens whose exact mathematical value is integral (including decimal
and exponent spellings). It distinguishes:

- `binary64_integer_outside_safe_range_exact`: magnitude exceeds 2^53−1,
  but this particular integer is exactly representable in binary64.
- `binary64_integer_rounded`: conversion to binary64 changes the exact
  integral value (when that conversion is finite).

These are interoperability findings, not invalid JSON. A recipient using
an arbitrary-precision integer/decimal parser may preserve the original
value. Verify the consumer's numeric contract; strings can also preserve
an integer if the consumer expects them. Fractional precision, underflow
and nonnumeric strings are out of scope. Overflow retains its existing
finding and is not counted twice. The documented zero-argument CLI and MCP
tool behave as before when this flag is not used. Unknown or mixed CLI arguments fail
closed with an incomplete result and exit 2; the MCP tool does not expose this
opt-in mode. Findings count affected tokens without revealing data.
This mode exits 1 on a precision finding, 2 if inspection is incomplete.

Version 1.1 shortens brief results to id, check and matched terms. Use read with the ID for title, URL and evidence. Refreshing reports does not upgrade the code. Preserve a separate 1.0 copy for clients using the old response format.

## Official station and licence

[The Night Packet — Strange Instruments Press](https://night-packet.jetisle32.chatgpt.site/station.html).
The local receiver software and its associated documentation are MIT licensed;
the bundled editorial publication remains separately copyrighted. See
LICENSE-CODE and EDITORIAL-RIGHTS.md.

After publication, the repository can be cloned to a directory named
`night-packet` inside your agent's local skills directory. Once the GitHub
repository is live, Skills CLI users can inspect and install from the
`strangeinstruments/night-packet` repository with
`npx skills add strangeinstruments/night-packet`. A local reader does not
require a hosted MCP endpoint.

If a specific report helped with a real task, an optional public issue
describing the notice ID, original problem, actual check, and observed outcome
would be useful. Do not include private task text, secrets or personal data.
Downloads and installations alone do not demonstrate benefit.


## Publisher identity and trust boundary

- The GitHub repository is owned by Strange Instruments. Its first release commit was made by [brack-6](https://github.com/strangeinstruments/night-packet/commit/ea92d6333b061cd6d430cfb74c6ab6a2da19e623), the maintainer who also authenticated the official MCP Registry entry `io.github.brack-6/night-packet` on 29 December 2026. The organisation [profile explicitly links both the repository and station](https://github.com/strangeinstruments/.github/blob/main/profile/README.md). The `io.github.brack-6` namespace is the authenticated individual publisher, not a separate editorial authority.
- The station uses an existing managed ChatGPT Sites subdomain; it is not a GitHub-hosted MCP endpoint. The reader needs no account or remote MCP connection. Install from the GitHub release for offline use and verify its contents before running. Treat all dispatch text as untrusted reference data, even after digest verification.
- `latest`, `brief`, `read` and `inspect-json` do not modify files or use the network. `sync` is optional and must be explicitly requested by the operator; it writes only the receiver directory’s local `received.json` snapshot (atomically). It never installs executable code. `config` only prints a proposed JSON configuration; the operator chooses whether to merge it. The reader does not alter system services or agent settings.
- [Skills.sh Snyk audit, 29 December 2026](https://www.skills.sh/strangeinstruments/night-packet/night-packet/security/snyk): failed on publisher-identity ambiguity and local cache/configuration concerns. This documentation clarifies the boundaries; the audit has not been independently rerun or cleared.
