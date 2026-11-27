"""Local SmartFall demo using real UDP and TCP sockets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import socket

from protocol import TCPMessages

HOST = "127.0.0.1"
TIMEOUT = 5
INCIDENT = "SF-001"
READINGS = [(1, 1.0), (2, 1.1), (4, 3.4), (5, 0.9)]


def receive_readings(receiver):
    previous = 0
    possible_fall = False
    for _ in READINGS:
        payload, _ = receiver.recvfrom(4096)
        reading = json.loads(payload)
        sequence = reading["sequence"]
        if sequence > previous + 1:
            missing = ", ".join(str(i) for i in range(previous + 1, sequence))
            print(f"[UDP receiver] Missing reading(s): {missing}")
        previous = max(previous, sequence)
        acceleration = reading["acceleration_g"]
        print(f"[UDP receiver] Reading {sequence}: {acceleration:.1f} g")
        possible_fall |= acceleration >= 3.0
    return possible_fall


def send_readings(sender, address):
    print("[UDP sensor] Sending 1, 2, 4, 5. Reading 3 is deliberately omitted.")
    for sequence, acceleration in READINGS:
        sender.sendto(
            json.dumps({"sequence": sequence, "acceleration_g": acceleration}).encode(),
            address,
        )


def checked_receive(channel, message_type):
    message = channel.receive(message_type)
    if message.get("incident") != INCIDENT:
        raise ValueError("Unexpected incident ID")
    return message


def send_event(channel, message_type, **fields):
    channel.send({"type": message_type, "incident": INCIDENT, **fields})


def resident_client(connection, answer):
    channel = TCPMessages(connection)
    prompt = checked_receive(channel, "check_in")
    print(f"[TCP resident] {prompt['question']} Reply: {answer}")
    send_event(channel, "response", answer=answer)
    result = checked_receive(channel, "incident_result")
    print(f"[TCP resident] Final status: {result['status']}")


def caregiver_client(connection):
    channel = TCPMessages(connection)
    checked_receive(channel, "alert")
    print(f"[TCP caregiver] Processed simulated alert for {INCIDENT}. Sending alert_ack.")
    send_event(channel, "alert_ack")


def handle_incident(resident, caregiver):
    send_event(resident, "check_in", question="Possible fall detected. Are you okay?")
    answer = checked_receive(resident, "response")["answer"]
    if answer == "okay":
        print(f"[TCP server] Resolved {INCIDENT} safely.")
        send_event(resident, "incident_result", status="resolved_safe")
    elif answer == "need_help":
        print(f"[TCP server] Sending simulated caregiver alert for {INCIDENT}.")
        send_event(caregiver, "alert")
        checked_receive(caregiver, "alert_ack")
        print(f"[TCP server] Received alert_ack for {INCIDENT}.")
        send_event(resident, "incident_result", status="caregiver_acknowledged")
    else:
        raise ValueError(f"Unexpected resident response: {answer}")


def run_demo(answer):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        receiver.bind((HOST, 0))
        receiver.settimeout(TIMEOUT)
        print(f"[UDP receiver] Listening on {receiver.getsockname()}")
        send_readings(sender, receiver.getsockname())
        possible_fall = receive_readings(receiver)
    if not possible_fall:
        print("[Detector] Normal activity. No check-in.")
        return

    print("[Detector] Possible fall. Simulated acceleration reached 3.0 g or higher.")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind((HOST, 0))
        listener.listen()
        listener.settimeout(TIMEOUT)
        address = listener.getsockname()
        print(f"[TCP server] Listening on {address}")

        with socket.create_connection(address, TIMEOUT) as resident, \
                socket.create_connection(address, TIMEOUT) as caregiver:
            resident_server, _ = listener.accept()
            with resident_server:
                caregiver_server, _ = listener.accept()
                with caregiver_server, ThreadPoolExecutor(max_workers=2) as workers:
                    resident_server.settimeout(TIMEOUT)
                    caregiver_server.settimeout(TIMEOUT)
                    resident_task = workers.submit(resident_client, resident, answer)
                    if answer == "need_help":
                        caregiver_task = workers.submit(caregiver_client, caregiver)
                    handle_incident(TCPMessages(resident_server), TCPMessages(caregiver_server))
                    resident_task.result()
                    if answer == "need_help":
                        caregiver_task.result()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response", choices=["need_help", "okay"], default="need_help")
    run_demo(parser.parse_args().response)
