import threading
import time

BUFFER_SIZE = 10  # max characters per buffer

# Two buffers (lists of characters)
buffer_a = []
buffer_b = []

# Shared state and synchronization primitives
active_buffer = "a"
lock = threading.Lock()

buffer_ready_event = threading.Event()       # producer -> consumer (buffer filled)
buffer_processed_event = threading.Event()   # consumer -> producer (buffer processed)
exit_event = threading.Event()

# Start with "processed" so producer can fill immediately
buffer_processed_event.set()

# Collected processed output
processed_stack = []


def get_active_buffer():
    """Return the buffer currently designated for producer writes."""
    return buffer_a if active_buffer == "a" else buffer_b


def get_inactive_buffer():
    """Return the buffer currently designated for consumer reads."""
    return buffer_b if active_buffer == "a" else buffer_a


def fill_buffer():
    """Producer: reads user input, chunks it, fills buffers, and signals consumer."""
    global active_buffer

    print("\nType your source code (type 'q' to quit):\n")

    while not exit_event.is_set():
        try:
            user_input = input("> ").strip()
        except EOFError:
            exit_event.set()
            buffer_ready_event.set()
            break

        # Quit condition
        if not user_input or user_input.lower() == "q":
            exit_event.set()
            buffer_ready_event.set()
            break

        # Break input into BUFFER_SIZE chunks
        for start in range(0, len(user_input), BUFFER_SIZE):
            chunk = user_input[start:start + BUFFER_SIZE]

            # Wait until consumer finishes previous buffer
            buffer_processed_event.wait()
            buffer_processed_event.clear()

            with lock:
                target = get_active_buffer()
                target.clear()
                target.extend(chunk)

                filled_name = active_buffer
                # Switch active buffer for the next chunk
                active_buffer = "b" if active_buffer == "a" else "a"

            print(f"[Producer] Filled buffer {filled_name.upper()} with {len(chunk)} chars")
            buffer_ready_event.set()

            # Small delay for demo visibility (optional)
            time.sleep(0.05)


def process_data():
    """Consumer: waits for a filled buffer, reads inactive buffer, and tokenizes it."""
    while True:
        buffer_ready_event.wait()
        buffer_ready_event.clear()

        if exit_event.is_set():
            break

        with lock:
            data = "".join(get_inactive_buffer())

        # Tokenize by whitespace (may be 0 or 1 tokens due to chunking)
        if data:
            words = data.split()
            if words:
                processed_stack.extend(words)
            print(f"[Consumer] Received {len(data)} chars, tokens -> {words}")

        # Simulate processing time (optional)
        time.sleep(0.15)

        buffer_processed_event.set()


if __name__ == "__main__":
    print("=== Double Buffer Multithreading Demo ===")
    print("Note: paste/type code on a single line.")

    producer_thread = threading.Thread(target=fill_buffer, daemon=True)
    consumer_thread = threading.Thread(target=process_data, daemon=True)

    producer_thread.start()
    consumer_thread.start()

    producer_thread.join()
    consumer_thread.join()

    print("\nProgram exited gracefully.")
    print(f"\nProcessed stack ({len(processed_stack)} words total):")
    print(processed_stack)

    # Save to output file
    try:
        with open("output.txt", "w", encoding="utf-8") as f:
            f.write("Processed Output (All Words)\n")
            f.write("=============================\n\n")
            for word in processed_stack:
                f.write(word + "\n")
        print("\nOutput saved successfully to 'output.txt'")
    except Exception as e:
        print(f"Error saving file: {e}")
