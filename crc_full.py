def parse_bits(text, name="code"):
    """Check that a string contains only 0 and 1 and return it cleaned."""
    text = text.strip().replace(" ", "")
    if not text or any(ch not in "01" for ch in text):
        raise ValueError(f"'{text}' is not a binary {name} (use only 0 and 1).")
    return text


def poly_to_binary(text):
    """Turn a polynomial like 'x^4 + x^3 + 1' into a binary string like '11001'."""
    sup = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    clean = text.lower().replace(" ", "").replace("**", "^").translate(sup)
    degrees = set()
    for term in clean.split("+"):
        if term == "1":
            degrees.add(0)
        elif term == "x":
            degrees.add(1)
        elif term.startswith("x") and term[1:].lstrip("^").isdigit():
            degrees.add(int(term[1:].lstrip("^")))
        else:
            raise ValueError(f"Cannot understand the term '{term}'. "
                             "Write the function like: x^4 + x^3 + 1")
    top = max(degrees)
    return "".join("1" if d in degrees else "0" for d in range(top, -1, -1))


def parse_generator(text):
    text = text.strip()
    if text and all(ch in "01 " for ch in text):   # also accept plain binary
        gen = text.replace(" ", "")
    else:
        gen = poly_to_binary(text)
    if len(gen) < 2 or gen[0] != "1":
        raise ValueError("The generator must have degree 1 or higher "
                         "(example: x^4 + x^3 + 1).")
    return gen


def xor_bits(a, b):
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def mod2_divide(dividend, generator):
    """Modulo-2 (XOR) division, printing every step. Returns the remainder."""
    n = len(generator)
    current = dividend[:n]
    step = 1
    for i in range(n, len(dividend) + 1):
        xor_with = generator if current[0] == "1" else "0" * n
        result = xor_bits(current, xor_with)
        print(f"  Step {step}: {current} XOR {xor_with} = {result}")
        step += 1
        current = result[1:] + dividend[i] if i < len(dividend) else result
    return current[1:]  # last (n-1) bits


def main():
    print("=== CRC: Sender + Receiver ===")
    while True:
        try:
            generator = parse_generator(input(
                "\nGenerator function G(x) (example: x^4 + x^3 + 1): "))
            r = len(generator) - 1
            print(f"G(x) in binary   : {generator}  (degree {r})")

            # ---------- SENDER ----------
            print("\n--- SENDER SIDE ---")
            data = parse_bits(input("Original data bits M(x): "), "data")
            padded = data + "0" * r
            print(f"\nAppend {r} zeros          : {padded}")
            print("\nDividing by the generator (modulo-2):")
            crc = mod2_divide(padded, generator)
            frame = data + crc
            print(f"\nRemainder R      : {crc}")
            print(f"CRC              : {crc}")
            print(f"Frame sent       : {frame}  (data + CRC)")

            # ---------- RECEIVER ----------
            print("\n--- RECEIVER SIDE ---")
            print("Now enter the data the receiver got (it may have errors).")
            received = parse_bits(input("Received data bits: "), "data")

            if len(received) != len(data):
                print(f"\nNote: sender sent {len(data)} bits but receiver got {len(received)}.")

            rx_frame = received + crc  # CRC already calculated on the sender side
            print(f"\nReceived data + CRC : {rx_frame}")
            print("\nDividing by the generator (modulo-2):")
            remainder = mod2_divide(rx_frame, generator)

            print(f"\nRemainder        : {remainder}")
            print()
            if set(remainder) == {"0"}:
                print("RESULT: Remainder is all 0 -> NO ERROR detected. The data is correct.")
            else:
                print("RESULT: Remainder is not 0 -> ERROR detected. The data has a problem.")
        except ValueError as e:
            print(f"\nInput problem: {e}")

        if input("\nTry again? (y/n): ").strip().lower() != "y":
            break
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
