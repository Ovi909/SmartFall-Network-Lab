# SmartFall Network Lab

SmartFall demonstrates how a fall-response system can send periodic sensor readings over UDP and exchange incident messages over TCP. The demo uses simulated readings and a simple acceleration threshold. The resident and caregiver are simulated clients running on the same computer.

## Run on macOS

Extract the ZIP to Downloads and open Terminal. Run:

```bash
cd ~/Downloads/SmartFall_Network_Lab
python3 demo.py
```

Python 3 is the only requirement. Run the safe scenario and tests with:

```bash
python3 demo.py --response okay
python3 -m unittest -v
```

## What to look for

| Screen output | Meaning |
|---|---|
| `Missing reading(s): 3` followed by readings 4 and 5 | The simulator deliberately omitted sequence number 3. The receiver sees the gap and continues. |
| `Possible fall detected` | The simulated 3.4 g reading exceeded the 3.0 g demo threshold. |
| `Received alert_ack for SF-001` | The simulated caregiver application processed the alert and sent its own acknowledgment. |
| `Final status: resolved_safe` | An okay response closes the incident without an alert. |

UDP preserves datagram boundaries and provides no built-in retransmission or in-order delivery. The receiver uses sequence numbers to notice gaps in this controlled run. TCP provides an ordered byte stream per connection. The application uses newline-delimited JSON and buffers partial reads to reconstruct each message. The caregiver's acknowledgment confirms application processing.

`demo.py` contains the UDP sender and receiver, the threshold detector, and the TCP incident workflow. `protocol.py` contains TCP framing. `test_demo.py` verifies framing and runs both scenarios through real sockets. `TEST_RESULTS.txt` records a verified run. `AI_DEVELOPMENT.md` documents how Codex helped build and test the project.

## Present in one minute

> SmartFall is a networking prototype for checking on a person after a possible fall. First I send simulated sensor readings over UDP. I deliberately skip number 3, and the receiver reports the gap while continuing to receive data. The 3.4 g reading triggers a check-in over TCP. When the resident asks for help, the server sends an alert to a separate simulated caregiver client. The caregiver sends an application acknowledgment, so the server knows the alert was processed. TCP gives us an ordered byte stream, so my receiver uses newline delimiters to recover each JSON message. I used Codex to implement and test that buffering, including a case where one read contains the end of one message and the start of another.

## Publish

On GitHub, create a repository named `smartfall-network-lab`. Use **Add file → Upload files** or **uploading an existing file** in an empty repository. Upload the extracted project files, then commit. Use a public repository if your course requires a public URL. Submit the repository link through your course portal. If a recording is requested, record the two demo runs in Terminal.
