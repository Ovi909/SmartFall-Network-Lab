# Agentic AI development log

The assignment called for a working TCP/UDP application and agentic AI during development. The design reused the SmartFall check-in and escalation concept with a standalone Python socket demo.

| Task | What Codex did | Evidence |
|---|---|---|
| Build the prototype | Created the UDP sensor sender and receiver, the TCP incident server, and the simulated resident and caregiver clients. | Both command-line scenarios completed over real localhost sockets. |
| Verify TCP framing | Used a deterministic test that splits one JSON message across reads and places the next full message in the second read. Implemented a buffer to keep the extra bytes for the next call. | The test reconstructed both messages using two reads. A separate test confirmed that early connection closure raises an error for a truncated frame. |
| Verify the application | Ran the help and safe scenarios in subprocesses and checked their output. | The help branch received `alert_ack` and continued beyond the UDP gap. The safe branch closed without caregiver activity. |

The runtime detector uses a threshold and the response flow uses explicit rules. The agentic AI contribution was in development and verification.
