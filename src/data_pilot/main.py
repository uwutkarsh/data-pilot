from data_pilot.sniffer.service import inspect_selected_file

def main() -> None:
    result = inspect_selected_file()

    if result is None:
        print("No file selected.")
        return

    print(f"Successfully read {result.bytes_read} bytes.")
    print(f"Encoding: {result.encoding.encoding}")
    print(f"Confidence: {result.encoding.confidence:.2f}")
    print(f"Detection method: {result.encoding.method}")


if __name__ == "__main__":
    main()
